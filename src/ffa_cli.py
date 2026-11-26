"""
===============================================================================
FILE FRAGMENTATION ANALYZER (FFA) - INTERACTIVE COMMAND-LINE INTERFACE (CLI)
===============================================================================
Course: Operating Systems Mini Project (2026)
Department: Electronics & Communication Engineering
Team Members:
  - Likhith V (USN: 1NT24EC071)
  - Kushal K  (USN: 1NT24EC070)
===============================================================================
"""

import os
import sys
import argparse
import json
from typing import List

# Local imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core_analyzer import FileFragmentationAnalyzer, Extent, DiagnosticMetrics

def render_ascii_heatmap(extents: List[Extent], total_clusters: int, width: int = 60) -> str:
    """
    Renders an ASCII block map visualizing physical block contiguity.
    """
    symbols = ['#', '=', '*', '+', '%', '@', '&', '$', '^', '~']
    grid = []

    for idx, ext in enumerate(extents):
        sym = symbols[idx % len(symbols)]
        blocks = max(1, int(round((ext.length / max(1, total_clusters)) * width)))
        grid.extend([sym] * blocks)

    grid = grid[:width]
    while len(grid) < width:
        grid.append('.')

    bar = "".join(grid)
    legend_items = [f"[{symbols[i % len(symbols)]}: Ext{i+1}]" for i in range(min(4, len(extents)))]
    legend_str = " ".join(legend_items)
    if len(extents) > 4:
        legend_str += f" ... (+{len(extents) - 4} more disjoint extents)"

    return f"[{bar}]\n  Extent Key: {legend_str}"


def display_cli_report(metrics: DiagnosticMetrics, extents: List[Extent]):
    print("\n" + "=" * 74)
    print(" SYSTEM PERFORMANCE & STORAGE ARCHITECTURE: FILE FRAGMENTATION ANALYZER")
    print(" Dept of ECE • OS Mini Project 2026 | Likhith V (071) & Kushal K (070)")
    print("=" * 74)
    print(f" Target Path              : {metrics.filepath}")
    print(f" Detected File System     : {metrics.filesystem_type}")
    print(f" File Size                : {metrics.file_size_bytes:,} bytes ({metrics.file_size_bytes / (1024*1024):.2f} MB)")
    print(f" Cluster (Block) Size     : {metrics.cluster_size_bytes:,} bytes")
    print(f" Total Clusters Allocated : {metrics.total_clusters:,}")
    print(f" Physical Extent Count    : {metrics.actual_extents} (Optimal Contiguous: {metrics.optimal_extents})")
    
    inode_desc = "Inline Inode Header (eh_depth = 0)" if not metrics.inode_metadata_bloat else f"Spilled B-Tree Block (eh_depth = {metrics.inode_extent_tree_depth})"
    print(f" Inode Extent Tree Depth  : {metrics.inode_extent_tree_depth} -> [{inode_desc}]")
    print("-" * 74)
    print(" [MATHEMATICAL FRAGMENTATION METRICS]")
    print(f"  • Fragmentation Index (FI)        : {metrics.fragmentation_index:.2f}%  (Normalized Cluster: {metrics.normalized_cluster_fi:.4f})")
    print(f"  • Read Amplification Factor (RAF) : {metrics.read_amplification_factor:.2f}x  [Cassuto et al., IEEE TIT 2025]")
    print(f"  • Average Extent Run Length       : {metrics.average_extent_length_clusters:.1f} clusters ({metrics.average_extent_length_kb:.1f} KB)")
    print(f"  • Mean Physical LBA Dispersal Gap : {metrics.lba_dispersal_factor:,.1f} sectors")
    
    overhead_status = "PASSED (< 50ms)" if metrics.target_overhead_met else "EXCEEDED"
    print(f"  • Kernel Extent Scan Latency      : {metrics.scan_overhead_ms:.3f} ms  [{overhead_status}]")
    print("-" * 74)
    print(" [STORAGE HARDWARE PHYSICS & BOTTLENECK ANALYSIS]")
    print(f"  • HDD Arm Seek Delay Estimate     : +{metrics.estimated_hdd_seek_latency_ms:.2f} ms mechanical repositioning")
    print(f"  • Predicted HDD Read Throughput   : {metrics.predicted_hdd_throughput_mb_s:.2f} MB/s (Baseline Contiguous: 180.0 MB/s)")
    print(f"  • SSD FTL Write Amplification     : {metrics.ssd_ftl_write_amplification:.2f}x (Wear Risk: {metrics.ssd_ftl_wear_risk})")
    print(f"  • DRAM-less HMB Cache Eviction    : {metrics.dramless_hmb_eviction_prob * 100:.1f}% risk of HMB thrashing [Fraggle, TCAD 2025]")
    print(f"  • Overall File Health Status      : {metrics.health_status}")
    print(f"  • Defragmentation Advisory        : {metrics.defrag_recommendation}")
    print("-" * 74)
    print(" [SPATIAL EXTENT ALLOCATION MAP]")
    print("  " + render_ascii_heatmap(extents, metrics.total_clusters, width=58))
    print("-" * 74)
    print(f"  {'#':<4} {'Logical Offset':<16} {'Physical LBA':<18} {'Length':<12} {'Contiguity':<12}")
    print("  " + "-" * 66)
    for ext in extents[:8]:
        contig_label = "Contiguous" if ext.is_contiguous else "DISJOINT"
        print(f"  {ext.extent_id:<4} {ext.logical_offset:<16} {ext.physical_lba:<18} {ext.length:<12} {contig_label:<12}")
    if len(extents) > 8:
        print(f"  ... (+{len(extents) - 8} additional extents omitted from summary)")
    print("=" * 74)


def main():
    parser = argparse.ArgumentParser(
        description="File Fragmentation Analyzer (FFA) — OS Mini Project (Dept of ECE, 2026)",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("target", nargs="?", default="", help="File or directory path to inspect")
    parser.add_argument("--simulate", action="store_true", help="Run in simulation mode across file systems")
    parser.add_argument("--fs", default="EXT4", choices=["EXT4", "FAT32", "F2FS", "NTFS"], help="File system for simulation")
    parser.add_argument("--clusters", type=int, default=256, help="Cluster count for simulation")
    parser.add_argument("--extents", type=int, default=12, help="Fragmented extents for simulation")
    parser.add_argument("--json", action="store_true", help="Output raw JSON metric structure")
    parser.add_argument("--dir", action="store_true", help="Walk directory tree and summarize all files")

    args = parser.parse_args()
    analyzer = FileFragmentationAnalyzer()

    if args.dir and args.target and os.path.isdir(args.target):
        print(f"[*] Traversing directory tree: {args.target}...")
        files_scanned = 0
        total_extents_all = 0
        high_frag_count = 0

        for root_dir, _, filenames in os.walk(args.target):
            for fname in filenames:
                fpath = os.path.join(root_dir, fname)
                try:
                    m, e = analyzer.analyze(fpath, simulate=False)
                    files_scanned += 1
                    total_extents_all += m.actual_extents
                    if m.fragmentation_index > 40.0:
                        high_frag_count += 1
                except Exception:
                    continue

        print(f"[+] Directory Scan Summary:")
        print(f"    • Total Files Scanned        : {files_scanned}")
        print(f"    • Total Extents Discovered   : {total_extents_all}")
        print(f"    • Highly Fragmented Files    : {high_frag_count} ({high_frag_count / max(1, files_scanned) * 100:.1f}%)")
        return

    # Single file analysis or simulation
    target = args.target if args.target else os.path.abspath(__file__)
    metrics, extents = analyzer.analyze(
        filepath=target,
        simulate=args.simulate,
        sim_clusters=args.clusters,
        sim_extents=args.extents,
        sim_fs=args.fs
    )

    if args.json:
        payload = {
            "metrics": metrics.to_dict(),
            "extents": [e.to_dict() for e in extents]
        }
        print(json.dumps(payload, indent=2))
    else:
        display_cli_report(metrics, extents)


if __name__ == "__main__":
    main()
