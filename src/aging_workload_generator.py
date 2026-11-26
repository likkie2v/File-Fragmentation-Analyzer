"""
===============================================================================
FILE FRAGMENTATION ANALYZER (FFA) - SYNTHETIC AGING & WORKLOAD CHURN ENGINE
===============================================================================
Course: Operating Systems Mini Project (2026)
Department: Electronics & Communication Engineering
Team Members:
  - Likhith V (USN: 1NT24EC071)
  - Kushal K  (USN: 1NT24EC070)

Theoretical Background:
  Replicates the mobile & OS storage aging mechanisms documented by:
  H. Choi, Y. Eom et al., "File Fragmentation in Mobile Devices: Measurement,
  Evaluation, and Treatment," IEEE Trans. Mobile Comput. (TMC), vol. 18, no. 9,
  pp. 2062–2076, 2019.

Description:
  Demonstrates how dynamic 4 KB SQLite commits, append logs, and interleaved
  write-delete cycles cause extreme physical extent scattering in modern
  file systems (ext4, NTFS, F2FS).
===============================================================================
"""

import os
import sys
import time
import random
import shutil
import tempfile
from typing import Dict, Any, List

# Ensure local imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core_analyzer import FileFragmentationAnalyzer, DiagnosticMetrics

class StorageAgingEngine:
    """Generates synthetic storage aging through controlled allocation holes and appends."""

    def __init__(self, base_dir: str = None):
        if base_dir is None:
            self.work_dir = os.path.join(tempfile.gettempdir(), "ffa_aging_testbed")
        else:
            self.work_dir = base_dir
        os.makedirs(self.work_dir, exist_ok=True)
        self.analyzer = FileFragmentationAnalyzer()

    def cleanup(self):
        """Removes temporary aging testbed artifacts."""
        if os.path.exists(self.work_dir):
            try:
                shutil.rmtree(self.work_dir)
            except Exception:
                pass

    def create_pristine_contiguous_file(self, filename: str = "pristine_file.dat", size_mb: int = 16) -> str:
        """
        Creates a clean, contiguous file by preallocating all blocks in a single write pass.
        Represents optimal storage allocation (E_actual = 1, FI = 0%).
        """
        filepath = os.path.join(self.work_dir, filename)
        chunk = b"\xAA" * (1024 * 1024)  # 1 MB chunk
        with open(filepath, "wb") as f:
            for _ in range(size_mb):
                f.write(chunk)
            f.flush()
            os.fsync(f.fileno())
        return filepath

    def create_fragmented_aged_file(
        self,
        filename: str = "aged_workload.db",
        iterations: int = 60,
        append_size_kb: int = 4
    ) -> str:
        """
        Synthetically ages the file system using the SQLite small-append pattern:
        1. Writes alternating dummy files to occupy neighboring clusters.
        2. Deletes every second dummy file, creating physical allocation holes.
        3. Appends 4 KB chunks to the target file, forcing non-contiguous extent allocation.
        """
        target_path = os.path.join(self.work_dir, filename)
        noise_files: List[str] = []

        # Step 1: Create initial base target
        with open(target_path, "wb") as f_target:
            f_target.write(b"\x00" * (append_size_kb * 1024))
            f_target.flush()
            os.fsync(f_target.fileno())

            # Step 2: Interleaved write-delete churn
            for step in range(iterations):
                # Allocate a noise file
                noise_path = os.path.join(self.work_dir, f"noise_{step}.tmp")
                with open(noise_path, "wb") as f_noise:
                    f_noise.write(os.urandom(random.randint(4, 32) * 1024))
                    f_noise.flush()
                    os.fsync(f_noise.fileno())
                noise_files.append(noise_path)

                # Append 4 KB to target file (emulating SQLite journal page commit)
                f_target.write(b"\x55" * (append_size_kb * 1024))
                f_target.flush()
                os.fsync(f_target.fileno())

                # Periodically punch holes by deleting older noise files
                if len(noise_files) > 4 and step % 2 == 0:
                    del_idx = random.randint(0, len(noise_files) - 2)
                    del_file = noise_files.pop(del_idx)
                    try:
                        os.remove(del_file)
                    except Exception:
                        pass

        # Cleanup remaining noise files
        for nf in noise_files:
            try:
                os.remove(nf)
            except Exception:
                pass

        return target_path

    def benchmark_read_performance(self, filepath: str, block_size_kb: int = 64) -> Dict[str, float]:
        """
        Measures sequential read throughput and latency on the given file.
        Clears OS cache influence as much as possible via repeated passes.
        """
        file_size = os.path.getsize(filepath)
        buffer_size = block_size_kb * 1024

        times = []
        bytes_read_total = 0

        # Perform 3 read passes
        for _ in range(3):
            t_start = time.perf_counter()
            with open(filepath, "rb") as f:
                while True:
                    data = f.read(buffer_size)
                    if not data:
                        break
                    bytes_read_total += len(data)
            t_elapsed = time.perf_counter() - t_start
            times.append(t_elapsed)

        min_time = min(times)
        throughput_mb_s = (file_size / (1024 * 1024)) / max(0.0001, min_time)

        return {
            "file_size_mb": round(file_size / (1024 * 1024), 2),
            "read_time_seconds": round(min_time, 4),
            "throughput_mb_s": round(throughput_mb_s, 2),
        }

    def run_comparative_experiment(self) -> Dict[str, Any]:
        """
        Executes a complete controlled experiment comparing:
          - Condition A: Pristine Contiguous File
          - Condition B: Synthetically Aged & Fragmented File
        """
        print("[*] Storage Aging Experiment: Initializing controlled workspace...")
        pristine_path = self.create_pristine_contiguous_file("baseline_pristine.dat", size_mb=8)
        aged_path = self.create_fragmented_aged_file("aged_sqlite_workload.db", iterations=80, append_size_kb=8)

        print("[*] Ingesting low-level extents for Condition A (Pristine)...")
        pristine_metrics, pristine_extents = self.analyzer.analyze(pristine_path)

        print("[*] Ingesting low-level extents for Condition B (Aged Workload)...")
        aged_metrics, aged_extents = self.analyzer.analyze(aged_path)

        print("[*] Benchmarking I/O throughput across conditions...")
        pristine_bench = self.benchmark_read_performance(pristine_path)
        aged_bench = self.benchmark_read_performance(aged_path)

        results = {
            "pristine": {
                "metrics": pristine_metrics.to_dict(),
                "benchmark": pristine_bench,
                "extent_count": len(pristine_extents)
            },
            "aged": {
                "metrics": aged_metrics.to_dict(),
                "benchmark": aged_bench,
                "extent_count": len(aged_extents)
            },
            "comparison": {
                "fragmentation_index_diff": round(aged_metrics.fragmentation_index - pristine_metrics.fragmentation_index, 2),
                "raf_multiplier": round(aged_metrics.read_amplification_factor / max(0.1, pristine_metrics.read_amplification_factor), 2),
                "predicted_seek_overhead_ms": aged_metrics.estimated_hdd_seek_latency_ms,
                "ssd_waf_increase": round(aged_metrics.ssd_ftl_write_amplification - pristine_metrics.ssd_ftl_write_amplification, 2)
            }
        }

        return results


if __name__ == "__main__":
    engine = StorageAgingEngine()
    try:
        report = engine.run_comparative_experiment()
        print("\n" + "=" * 72)
        print(" EXPERIMENTAL BENCHMARK RESULTS (STORAGE AGING VALIDATION)")
        print("=" * 72)
        p = report["pristine"]["metrics"]
        a = report["aged"]["metrics"]
        print(f" Condition A (Pristine): Extents = {p['actual_extents']}, FI = {p['fragmentation_index']}%, RAF = {p['read_amplification_factor']}x")
        print(f" Condition B (Aged)    : Extents = {a['actual_extents']}, FI = {a['fragmentation_index']}%, RAF = {a['read_amplification_factor']}x")
        print(f" Extent Dispersal Gap  : {a['lba_dispersal_factor']} sectors")
        print(f" Inode Tree Depth      : {a['inode_extent_tree_depth']} (Bloat: {a['inode_metadata_bloat']})")
        print(f" HDD Seek Overhead     : +{a['estimated_hdd_seek_latency_ms']:.2f} ms")
        print(f" SSD WAF Multiplier    : {a['ssd_ftl_write_amplification']:.2f}x (Wear Risk: {a['ssd_ftl_wear_risk']})")
        print("=" * 72)
    finally:
        engine.cleanup()
