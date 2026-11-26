# File Fragmentation Analyzer (FFA)
### A Low-Level Block Mapping, Extent Inspection, and I/O Degradation Diagnostic Tool for Modern Storage File Systems

**Course:** Operating Systems Mini Project (2026)  
**Department:** Department of Electronics & Communication Engineering  
**Project Team Members:**
* **Likhith V** — USN: `1NT24EC071`
* **Kushal K** — USN: `1NT24EC070`

---

## 1. Project Overview & Motivation

In modern operating systems, file systems allocate physical non-volatile storage in discrete cluster units (typically 4 Kilobytes). As files undergo dynamic expansion, truncation, and interleaved appends over time (**file system aging**), contiguous free blocks become fragmented across non-adjacent physical sectors.

While legacy operating systems literature emphasized mechanical Hard Disk Drive (HDD) seek delays, contemporary storage research reveals that modern Solid State Drives (SSDs) and NVMe flash memory also suffer critical degradation from extent scattering:
1. **Flash Translation Layer (FTL) Mapping Bloat:** Millions of random 4KB Logical Block Address (LBA) to Physical Block Address (PBA) translation entries exhaust flash controller memory.
2. **DRAM-Less Host Memory Buffer (HMB) Thrashing:** On DRAM-less SSDs, fragmented extents trigger frequent cache line evictions, forcing slow flash lookups.
3. **Garbage Collection Storms:** Scattered blocks force controllers into continuous block erase recycles, escalating the **Write Amplification Factor (WAF up to 3x)** and wearing out NAND cells prematurely.
4. **Inode Extent Tree Bloat:** In Linux ext4, inodes store 4 extents inline (`eh_depth = 0`). Exceeding 4 extents forces allocations of multi-level B-tree index blocks, incurring auxiliary metadata disk reads.

The **File Fragmentation Analyzer (FFA)** provides a lightweight, zero-overhead diagnostic tool capable of real-time physical extent inspection and performance degradation quantification without reading file payloads into memory.

---

## 2. System Architecture & 3-Tier Design

```
+-------------------------------------------------------------------------------+
|                       USER INTERFACE & REPORTING LAYER                        |
|  - Interactive Tkinter Desktop GUI (Spatial Block Heatmap Grid)               |
|  - High-Speed Command Line Interface (CLI) with ASCII Allocation Map          |
|  - Automated Audit Report Generator (HTML5 / SVG Dashboard, JSON, CSV)        |
+-------------------------------------------------------------------------------+
                                        │
+---------------------------------------▼---------------------------------------+
|                    STATISTICAL METRICS & HARDWARE MODEL                       |
|  - Fragmentation Index (FI %): FI = (1 - E_optimal / E_actual) * 100%         |
|  - Read Amplification Factor (RAF): Cassuto et al. (IEEE TIT 2025)            |
|  - LBA Dispersal Factor (LDF) & Inode Extent Tree Depth (eh_depth)           |
|  - HDD Seek Latency & SSD FTL Write Amplification Modeling                    |
+-------------------------------------------------------------------------------+
                                        │
+---------------------------------------▼---------------------------------------+
|                      OS KERNEL VFS INTERFACE ABSTRACTION                      |
|  [Linux Platform]:                                                            |
|    - sys_ioctl with FS_IOC_FIEMAP (queries ext4 / XFS / Btrfs extent trees)   |
|  [Windows Platform]:                                                          |
|    - Win32 DeviceIoControl with FSCTL_GET_RETRIEVAL_POINTERS (NTFS MFT data)  |
|  [Cross-FS Simulator]:                                                        |
|    - Synthetic extent modeling for EXT4, FAT32, F2FS, and NTFS                |
+-------------------------------------------------------------------------------+
```

---

## 3. Mathematical Metric Formulations

### 1. Fragmentation Index ($FI$)
Quantifies non-contiguity relative to the theoretical minimal physical extents:
$$FI = \left(1 - \frac{E_{\text{optimal}}}{E_{\text{actual}}}\right) \times 100\%$$
*(For a single contiguous file, $E_{\text{optimal}} = 1$. When $E_{\text{actual}} = 1$, $FI = 0\%$. For 14 extents, $FI = 92.86\%$.)*

### 2. Read Amplification Factor ($RAF$)
Adopted directly from **Cassuto et al. (IEEE Transactions on Information Theory, Nov 2025)**:
$$RAF = \frac{E_{\text{actual}}}{E_{\text{optimal}}}$$
Measures the multiplier of split I/O requests dispatched to the storage controller.

### 3. Mean LBA Dispersal Factor ($LDF$)
Measures the mean physical sector jump distance across non-contiguous extents:
$$LDF = \frac{1}{E - 1} \sum_{i=1}^{E-1} \left| \text{LBA}_{i+1}^{\text{start}} - \text{LBA}_i^{\text{end}} \right|$$

### 4. HDD Seek Latency & Sequential Throughput Collapse
$$T_{\text{seek}} = (E_{\text{actual}} - 1) \times (t_{\text{seek\_arm}} + t_{\text{rotational\_delay}})$$
*(Where average arm repositioning is 8.5 ms and 7200 RPM rotational latency is 4.16 ms).*  
Sequential throughput collapses from 180 MB/s down to $<25$ MB/s.

---

## 4. Repository Structure

```
file-fragmentation-analyzer/
├── src/
│   ├── fiemap_engine.c              # High-performance C core for Linux ioctl(FS_IOC_FIEMAP)
│   ├── core_analyzer.py             # Kernel abstraction (Win32 FSCTL, Linux FIEMAP, Simulator)
│   ├── aging_workload_generator.py  # Synthetic SQLite 4KB write-delete aging engine
│   ├── ffa_gui.py                   # Interactive Tkinter Graphical Disk Map & Dashboard
│   └── ffa_cli.py                   # Interactive Command-Line Interface tool
├── testbed/
│   └── setup_loop_testbed.sh        # Linux virtual loop device script (losetup, debugfs verification)
├── scripts/
│   └── generate_report.py           # Automated audit generator (JSON, CSV, HTML5/SVG)
├── docs/
│   └── 15_MINUTE_PRESENTATION_SCRIPT.md # Verbatim 15-minute presentation & defense script
├── reports/                         # Generated audit reports
└── README.md                        # Documentation
```

---

## 5. Quick Start & Execution Guide

### Option A: Launch Interactive Graphical Disk Map (GUI)
Run the desktop GUI with interactive block heatmaps and real-time telemetry:
```bash
python src/ffa_gui.py
```

### Option B: Run Command-Line Interface (CLI)
Analyze an individual file directly:
```bash
python src/ffa_cli.py path/to/target_file.dat
```
Run cross-file system simulation (e.g. EXT4 with 384 clusters and 14 extents):
```bash
python src/ffa_cli.py --simulate --fs EXT4 --clusters 384 --extents 14
```
Scan an entire directory tree:
```bash
python src/ffa_cli.py --dir /var/log
```

### Option C: Compile Linux C Kernel FIEMAP Engine
On Linux / Ubuntu 24.04 LTS:
```bash
gcc -O2 -Wall -D_GNU_SOURCE src/fiemap_engine.c -o src/fiemap_engine
./src/fiemap_engine /path/to/file --json
```

### Option D: Run Synthetic Storage Aging Experiment
Simulate the real-world SQLite 4KB dynamic append churn documented by Choi et al.:
```bash
python src/aging_workload_generator.py
```

### Option E: Generate Diagnostic Audit Reports (HTML5 + CSV + JSON)
```bash
python scripts/generate_report.py --simulate
```

### Option F: Run Linux Virtual Loop Testbed (Root required)
```bash
sudo bash testbed/setup_loop_testbed.sh
```

---

## 6. Academic References (IEEE Xplore Digital Library)

1. **[IEEE TMC 2019]** H. Choi, Y. Eom et al., *"File Fragmentation in Mobile Devices: Measurement, Evaluation, and Treatment,"* **IEEE Transactions on Mobile Computing**, vol. 18, no. 9, pp. 2062–2076, 2019.
2. **[IEEE TCAD 2025]** K. Zhang, M. Lin et al., *"Fraggle: Reducing File Fragmentation on DRAM-Less SSD,"* **IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems**, vol. 45, no. 3, pp. 1262–1275, Jan. 2025.
3. **[IEEE TIT 2025]** Y. Cassuto et al., *"Reducing Fragmentation in Data Deduplication Systems via Partial Repetition and Coding,"* **IEEE Transactions on Information Theory**, vol. 71, no. 11, pp. 8324–8345, Nov. 2025.
4. **[IEEE TC 2026]** Y. Cheng et al., *"Access-Aware Defragmenter: File Defragmentation Tool Based on File Access Pattern,"* **IEEE Transactions on Computers**, Early Access, 2026.
