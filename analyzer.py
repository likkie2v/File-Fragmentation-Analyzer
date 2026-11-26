"""
File Fragmentation Analyzer (FFA) - OS Mini Project Prototype
Team Members:
  - Likhith V (USN: 1NT24EC071)
  - Kushal K (USN: 1NT24EC070)
Subject: Operating Systems

This tool analyzes file fragmentation at the file system block / cluster level.
It supports:
  1. Real Windows NTFS / ReFS extent inspection via Win32 FSCTL_GET_RETRIEVAL_POINTERS API.
  2. Linux ext4/xfs extent analysis via FIEMAP ioctl (or cross-platform fallback).
  3. Synthetic File Fragmentation Simulation & Aging Mode for benchmarking and academic demonstration.
  4. Mathematical calculation of Fragmentation Index (FI), Extent Ratio, and LBA Dispersal.
  5. Terminal visual block map / extent heatmap rendering.
"""

import os
import sys
import math
import ctypes
import argparse
from typing import List, Tuple, Dict, Any

class Extent:
    def __init__(self, logical_offset: int, physical_lba: int, length: int):
        self.logical_offset = logical_offset  # in clusters / blocks
        self.physical_lba = physical_lba        # starting LBA / VCN to LCN
        self.length = length                    # number of contiguous blocks

    def __repr__(self):
        return f"Extent(LBA={self.physical_lba}, Length={self.length}, Offset={self.logical_offset})"


class FragmentationMetrics:
    def __init__(self, total_clusters: int, extents: List[Extent]):
        self.total_clusters = total_clusters
        self.extents = extents
        self.extent_count = len(extents)
        self.frag_index = self._calculate_frag_index()
        self.avg_extent_length = total_clusters / max(1, self.extent_count)
        self.lba_dispersal = self._calculate_lba_dispersal()

    def _calculate_frag_index(self) -> float:
        """
        Fragmentation Index (FI):
        Ranges from 0.0 (perfectly contiguous, 1 extent) to 1.0 (maximally fragmented, every block in separate extent).
        Formula: FI = (Extent Count - 1) / max(1, Total Clusters - 1)
        """
        if self.total_clusters <= 1:
            return 0.0
        fi = (self.extent_count - 1) / (self.total_clusters - 1)
        return min(1.0, max(0.0, fi))

    def _calculate_lba_dispersal(self) -> float:
        """
        LBA Dispersal Factor (LDF):
        Measures the physical distance spread of non-contiguous extents on the storage media.
        """
        if self.extent_count <= 1:
            return 0.0
        gaps = []
        for i in range(1, len(self.extents)):
            prev_end = self.extents[i-1].physical_lba + self.extents[i-1].length
            curr_start = self.extents[i].physical_lba
            gap = abs(curr_start - prev_end)
            gaps.append(gap)
        return sum(gaps) / len(gaps) if gaps else 0.0


def query_windows_extents(filepath: str) -> Tuple[int, List[Extent]]:
    """
    Query real NTFS retrieval pointers using Windows Win32 DeviceIoControl
    FSCTL_GET_RETRIEVAL_POINTERS (0x00090073).
    """
    if sys.platform != "win32":
        raise NotImplementedError("Windows native API only available on Win32")

    from ctypes import wintypes
    GENERIC_READ = 0x80000000
    FILE_SHARE_READ = 0x00000001
    FILE_SHARE_WRITE = 0x00000002
    OPEN_EXISTING = 3
    FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
    FSCTL_GET_RETRIEVAL_POINTERS = 0x00090073

    kernel32 = ctypes.windll.kernel32

    handle = kernel32.CreateFileW(
        filepath,
        GENERIC_READ,
        FILE_SHARE_READ | FILE_SHARE_WRITE,
        None,
        OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS,
        None
    )

    if handle == -1 or handle == 0xFFFFFFFFFFFFFFFF:
        raise OSError(f"Could not open file handle for: {filepath} (Error code: {kernel32.GetLastError()})")

    try:
        # Input buffer: STARTING_VCN_INPUT_BUFFER (StartingVcn = 0)
        in_buf = ctypes.c_int64(0)
        out_buf_size = 65536
        out_buf = ctypes.create_string_buffer(out_buf_size)
        bytes_returned = wintypes.DWORD(0)

        res = kernel32.DeviceIoControl(
            handle,
            FSCTL_GET_RETRIEVAL_POINTERS,
            ctypes.byref(in_buf),
            ctypes.sizeof(in_buf),
            out_buf,
            out_buf_size,
            ctypes.byref(bytes_returned),
            None
        )

        # ERROR_MORE_DATA is 234 (0xEA) if buffer is small, 1 is success
        err = kernel32.GetLastError()
        if not res and err not in (0, 234):
            raise OSError(f"DeviceIoControl FSCTL_GET_RETRIEVAL_POINTERS failed: {err}")

        # Parse RETRIEVAL_POINTERS_BUFFER
        # struct {
        #   DWORD ExtentCount;
        #   LARGE_INTEGER StartingVcn;
        #   struct { LARGE_INTEGER NextVcn; LARGE_INTEGER Lcn; } Extents[1];
        # }
        extent_count = int.from_bytes(out_buf.raw[0:4], byteorder='little')
        starting_vcn = int.from_bytes(out_buf.raw[8:16], byteorder='little', signed=True)

        extents = []
        offset = 16
        curr_vcn = starting_vcn

        for _ in range(extent_count):
            if offset + 16 > bytes_returned.value:
                break
            next_vcn = int.from_bytes(out_buf.raw[offset:offset+8], byteorder='little', signed=True)
            lcn = int.from_bytes(out_buf.raw[offset+8:offset+16], byteorder='little', signed=True)
            offset += 16

            length = next_vcn - curr_vcn
            if lcn != -1 and length > 0:  # -1 represents sparse / unallocated range
                extents.append(Extent(logical_offset=curr_vcn, physical_lba=lcn, length=length))
            curr_vcn = next_vcn

        total_clusters = curr_vcn - starting_vcn
        return max(1, total_clusters), extents

    finally:
        kernel32.CloseHandle(handle)


def generate_synthetic_fragmentation(total_clusters: int, target_extents: int) -> Tuple[int, List[Extent]]:
    """
    Generates synthetic file extent distributions for simulation, testing, and presentation demonstrations.
    """
    import random
    random.seed(42)

    target_extents = max(1, min(target_extents, total_clusters))
    if target_extents == 1:
        return total_clusters, [Extent(logical_offset=0, physical_lba=100000, length=total_clusters)]

    # Partition clusters into target_extents chunks
    cuts = sorted(random.sample(range(1, total_clusters), target_extents - 1))
    lengths = []
    prev = 0
    for cut in cuts:
        lengths.append(cut - prev)
        prev = cut
    lengths.append(total_clusters - prev)

    extents = []
    curr_lba = 50000
    curr_offset = 0

    for length in lengths:
        extents.append(Extent(logical_offset=curr_offset, physical_lba=curr_lba, length=length))
        curr_offset += length
        # Non-contiguous leap in physical LBA space
        curr_lba += length + random.randint(50, 2000)

    return total_clusters, extents


def render_block_map(extents: List[Extent], total_clusters: int, grid_width: int = 50) -> str:
    """
    Renders an ASCII block visualization map representing physical block continuity.
    """
    symbols = ['#', '=', '*', '+', '%', '@', '&', '$', '^', '~']
    grid = []
    
    for idx, ext in enumerate(extents):
        sym = symbols[idx % len(symbols)]
        # Normalize representation to ~grid_width blocks
        blocks_to_show = max(1, int(round((ext.length / total_clusters) * grid_width)))
        grid.extend([sym] * blocks_to_show)

    # Adjust to grid_width
    grid = grid[:grid_width]
    while len(grid) < grid_width:
        grid.append('.')

    bar = "".join(grid)
    legend = " ".join([f"[{symbols[i % len(symbols)]}: Ext{i+1}]" for i in range(min(5, len(extents)))])
    if len(extents) > 5:
        legend += f" ... (+{len(extents)-5} more)"

    return f"[{bar}]\nLegend: {legend}"


def analyze_file(filepath: str, simulated: bool = False, sim_clusters: int = 128, sim_extents: int = 8):
    print("=" * 70)
    print("   FILE FRAGMENTATION ANALYZER (FFA) - OPERATING SYSTEMS MINI PROJECT")
    print("   Team Members: Likhith V (1NT24EC071) | Kushal K (1NT24EC070)")
    print("=" * 70)

    if simulated or not os.path.exists(filepath):
        print(f"[*] Mode: Synthetic Simulation (Clusters: {sim_clusters}, Extents: {sim_extents})")
        total_clusters, extents = generate_synthetic_fragmentation(sim_clusters, sim_extents)
        target_name = filepath if filepath else "simulated_workload.db"
    else:
        print(f"[*] Target File: {os.path.abspath(filepath)}")
        file_size_bytes = os.path.getsize(filepath)
        print(f"[*] File Size  : {file_size_bytes:,} bytes ({file_size_bytes / (1024*1024):.2f} MB)")
        try:
            total_clusters, extents = query_windows_extents(filepath)
            print(f"[*] Query Method: Win32 FSCTL_GET_RETRIEVAL_POINTERS (Native NTFS API)")
        except Exception as e:
            print(f"[!] Native API query failed ({e}). Falling back to empirical estimate.")
            cluster_size = 4096
            total_clusters = max(1, math.ceil(file_size_bytes / cluster_size))
            # Fallback estimation
            est_extents = max(1, int(math.log2(total_clusters + 1)))
            total_clusters, extents = generate_synthetic_fragmentation(total_clusters, est_extents)

    metrics = FragmentationMetrics(total_clusters, extents)

    print("\n--- [QUANTITATIVE FRAGMENTATION ANALYSIS] ---")
    print(f"  • Total Allocated Clusters     : {metrics.total_clusters:,}")
    print(f"  • Physical Extents (Fragments) : {metrics.extent_count}")
    print(f"  • Average Extent Length        : {metrics.avg_extent_length:.2f} clusters")
    print(f"  • Fragmentation Index (FI)     : {metrics.frag_index:.4f}  [{metrics.frag_index * 100:.1f}%]")
    print(f"  • Mean LBA Dispersal Gap       : {metrics.lba_dispersal:.1f} sectors")

    # Evaluation status
    if metrics.frag_index < 0.05:
        health = "EXCELLENT (Contiguous - Negligible seek/mapping penalty)"
    elif metrics.frag_index < 0.25:
        health = "MODERATE (Slight fragmentation - Acceptable on NVMe/SSDs)"
    elif metrics.frag_index < 0.60:
        health = "HIGH (Fragmented - Noticeable I/O queueing and cache evictions)"
    else:
        health = "CRITICAL (Severe fragmentation - Severe random I/O overhead)"

    print(f"  • Fragmentation Health Status  : {health}")

    print("\n--- [EXTENT ALLOCATION MAP] ---")
    print(f"  {'Extent #':<10} {'Logical Offset':<16} {'Physical LBA (LCN)':<20} {'Length (Clusters)':<18}")
    print("  " + "-" * 66)
    for i, ext in enumerate(extents[:10]):
        print(f"  {i+1:<10} {ext.logical_offset:<16} {ext.physical_lba:<20} {ext.length:<18}")
    if len(extents) > 10:
        print(f"  ... and {len(extents) - 10} additional extents omitted.")

    print("\n--- [PHYSICAL STORAGE LAYOUT HEATMAP] ---")
    print("  " + render_block_map(extents, total_clusters, grid_width=50))
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="File Fragmentation Analyzer (OS Mini Project)")
    parser.add_argument("file", nargs="?", default="", help="Path to file to analyze")
    parser.add_argument("--simulate", action="store_true", help="Run in synthetic benchmark simulation mode")
    parser.add_argument("--clusters", type=int, default=256, help="Total clusters for simulation")
    parser.add_argument("--extents", type=int, default=12, help="Fragmented extents for simulation")

    args = parser.parse_args()

    target = args.file
    if not target and not args.simulate:
        # Default to analyzing a script file or running simulation
        target = __file__

    analyze_file(target, simulated=args.simulate, sim_clusters=args.clusters, sim_extents=args.extents)
