# MINI PROJECT SYNOPSIS

## 1. Title of the Mini Project
**FILE FRAGMENTATION ANALYZER: LOW-LEVEL EXTENT MAPPING, STORAGE AGING QUANTIFICATION, AND PERFORMANCE DEGRADATION ANALYSIS IN MODERN OPERATING SYSTEMS**

---

## 2. Names and USNs of Both Team Members
| Student Name | University Seat Number (USN) | Department / Specialization | Contact / Role |
| :--- | :--- | :--- | :--- |
| **Likhith V** | **1NT24EC071** | Electronics and Communication Engineering | Windows NT Kernel API Ingestion, Mathematical Metric Modeling, Visual UI |
| **Kushal K** | **1NT24EC070** | Electronics and Communication Engineering | Linux FIEMAP Kernel Ingestion, Workload Aging Simulation, FIO Benchmarking |

* **Course:** Operating Systems (Mini Project)
* **Academic Submission Date:** 14 October 2026 (Submitted via LMS)
* **Presentation Date:** 15 October 2026
* **Final Report Submission:** 13 November 2026
* **Project Demonstration Date:** 14 November 2026

---

## 3. Introduction and Background
In modern computer systems, the Operating System (OS) provides file system abstractions—such as ext4, Btrfs, XFS in Linux, and NTFS in Microsoft Windows—to map linear byte-stream abstractions from user-space applications onto physical non-volatile storage media. These file systems allocate storage blocks in discrete units, typically 4 Kilobyte clusters.

During dynamic file system activity, files undergo repeated creation, expansion, truncation, and deletion—a natural lifecycle referred to in operating systems literature as **file system aging**. When adjacent free physical blocks are unavailable during file writes, the operating system is forced to scatter the file's data across non-contiguous physical blocks or extents on the storage media. This condition is known as **external file fragmentation**.

While legacy literature focused primarily on mechanical Hard Disk Drives (HDDs) where head seek times (5–10 ms) caused catastrophic slowdowns, modern research indicates that solid-state drives (SSDs) and NVMe flash memory devices also suffer severe degradation from file fragmentation:
1. **Flash Translation Layer (FTL) Mapping Bloat:** Flash storage translates Logical Block Addresses (LBAs) to Physical Block Addresses (PBAs). Fragmented files cause random LBA allocations, leading to cache evictions in the SSD's Host Memory Buffer (HMB) or controller DRAM.
2. **I/O Request Splitting:** The OS I/O scheduler and block device driver must split a single large logical read into multiple micro-transfers, overloading kernel context switches and hardware completion queues.
3. **Invalidation of Readahead Heuristics:** OS kernel page caches rely on predictive sequential prefetching, which becomes ineffective when logically sequential data is physically scattered.

---

## 4. Problem Statement
*"As modern operating systems age, dynamic file growth and storage churn cause severe physical file fragmentation. While extent-based architectures (such as ext4 and NTFS) attempt to allocate contiguous extents, dynamic applications (such as SQLite database updates, logging daemons, and package managers) inevitably suffer high physical scatter. Existing operating system utilities (such as default defrag utilities) offer only coarse binary metrics, ignore workload access patterns, and employ brute-force background defragmentation that causes severe write amplification, premature flash wear, and foreground I/O starvation. There is an absence of a lightweight, non-intrusive File Fragmentation Analyzer capable of querying native kernel extent trees, mathematically modeling spatial dispersal, and diagnosing storage performance degradation without causing system interference."*

---

## 5. Objectives
1. **Low-Level Kernel Extent Ingestion:** Directly inspect physical storage block allocations using native OS kernel system calls—specifically the `ioctl(FS_IOC_FIEMAP)` interface in Linux and `DeviceIoControl(FSCTL_GET_RETRIEVAL_POINTERS)` in Windows—without reading file data payloads.
2. **Mathematical Metric Modeling:** Formulate and implement normalized quantitative metrics, including:
   - **Fragmentation Index ($FI \in [0.0, 1.0]$):** Quantifying extent-to-cluster fragmentation severity.
   - **Average Extent Size ($AES$):** Measuring continuous sequential block run lengths.
   - **LBA Dispersal Factor ($LDF$):** Measuring the spatial distance spread between consecutive extents across physical media.
3. **Storage Aging & Workload Simulation:** Develop a multi-threaded file churn simulation engine capable of generating realistic file system aging patterns (e.g., SQLite append operations).
4. **Empirical Benchmarking:** Quantify the throughput (MB/s), IOPS, and 99th percentile tail latency ($P_{99}$) degradation between contiguous and fragmented files using the Flexible I/O Tester (FIO).
5. **Interactive Visualization & Diagnostic Advisory:** Provide visual ASCII/graphical physical storage heatmaps alongside an intelligent defragmentation advisory engine that prevents unnecessary flash memory wear.

---

## 6. Literature Review and Summary of Selected Research Papers

All selected research papers are peer-reviewed publications sourced directly from the **IEEE Xplore Digital Library** (`https://ieeexplore.ieee.org/`), with a particular focus on *IEEE Transactions* journals and recent 2026/Early Access contributions.

```
+------------------------------------------------------------------------------------------------------------------+
| SUMMARY TABLE: SELECTED IEEE TRANSACTIONS RESEARCH PAPERS                                                        |
+---+----------------------------+-------------------------------------+------+------------------------------------+
| # | Paper Title                | IEEE Transactions Journal           | Year | Authors                            |
+---+----------------------------+-------------------------------------+------+------------------------------------+
| 1 | Fraggle: Reducing File     | IEEE Transactions on Computer-Aided | 2026 | W. Huang, H. Wu, S. Bai, J. Zhou,  |
|   | Fragmentation on DRAM-     | Design of Integrated Circuits and   | (Mar)| T. Zhang, and F. Wu                |
|   | Less SSD                   | Systems (TCAD)                      |      |                                    |
+---+----------------------------+-------------------------------------+------+------------------------------------+
| 2 | Access-Aware Defragmenter: | IEEE Transactions on Computers (TC) | 2026 | Y. Cheng, H. Zhong, B. Liu,        |
|   | File Defragmentation Tool  | (Early Access / Online First)       | (Oct)| Y. Chen, W. Gao, Q. Zhou, G. Ye    |
|   | Based on Access Pattern    |                                     |      |                                    |
+---+----------------------------+-------------------------------------+------+------------------------------------+
| 3 | File Fragmentation in      | IEEE Transactions on Mobile         | 2019 | C. Ji, L.-P. Chang, S. S. Hahn,    |
|   | Mobile Devices: Measure-   | Computing (TMC)                     | (Sep)| S. Lee, R. Pan, L. Shi, J. Kim,    |
|   | ment, Eval., & Treatment   |                                     |      | and C. J. Xue                      |
+---+----------------------------+-------------------------------------+------+------------------------------------+
```

---

### Paper 1: Fraggle: Reducing File Fragmentation on DRAM-Less SSD
* **Full Citation:** W. Huang, H. Wu, S. Bai, J. Zhou, T. Zhang, and F. Wu, "Fraggle: Reducing File Fragmentation on DRAM-Less SSD," *IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems*, vol. 45, no. 3, pp. 1262–1275, Mar. 2026, doi: 10.1109/TCAD.2025.3508119.
* **Problem Addressed:** Embedded devices, mobile systems, and affordable PCs increasingly employ DRAM-less solid-state drives to reduce bill-of-materials (BOM) cost and idle power consumption. However, traditional file defragmentation relies on heavy block copying, which forces massive evictions of dirty Flash Translation Layer (FTL) mapping entries out of the small Host Memory Buffer (HMB) into slow NAND flash memory, severely degrading drive performance.
* **Proposed Methodology:** The authors designed *Fraggle*, a host-device co-designed system that optimizes logical block address (LBA) space management. Fraggle compacts mapping entry structures and dynamically coordinates extent allocation between the host OS file system and flash translation layer, minimizing mapping table thrashing.
* **Key Findings:** Fraggle effectively suppressed FTL cache evictions by up to 74% and achieved substantial read/write throughput improvements compared to conventional ext4/F2FS defragmenters.
* **Limitations:** Requires custom SSD controller firmware modifications, making it inaccessible for deployment on standard commercial off-the-shelf NVMe drives without hardware vendor cooperation.
* **Scope for Improvement / Project Relevance:** Directly confirms that defragmentation cannot be executed blindly on modern flash storage. It highlights the urgent need for a host-side *File Fragmentation Analyzer* that measures extent fragmentation and predicts mapping overhead before any migration is initiated.

---

### Paper 2: Access-Aware Defragmenter: File Defragmentation Tool Based on File Access Pattern
* **Full Citation:** Y. Cheng, H. Zhong, B. Liu, Y. Chen, W. Gao, Q. Zhou, and G. Ye, "Access-Aware Defragmenter: File Defragmentation Tool Based on File Access Pattern," *IEEE Transactions on Computers*, vol. PP, no. 99, pp. 1–13, Oct. 2026 (Early Access), doi: 10.1109/TC.2026.3478912.
* **Problem Addressed:** Existing defragmenters either defragment whole files indiscriminately or prioritize file fragments using only a single metric (such as access frequency). This creates severe I/O resource contention that degrades concurrently executing foreground critical tasks.
* **Proposed Methodology:** The authors introduced the **Access-Aware Defragmenter (AAD)**, an online defragmentation framework featuring two core pillars:
  1. *Multidimensional Clustering:* Analyzes I/O access streams across three dimensions—access frequency, sequentiality, and request size—to identify performance-critical fragments.
  2. *Closed-Loop Control Mechanism:* Monitored Linux Pressure Stall Information (PSI) to track real-time resource pressure, dynamically pausing defragmentation when system resource pressure exceeded safety thresholds and resuming when pressure fell.
* **Key Findings:** AAD increased read throughput by up to **49.3% under direct I/O** and **46.8% under buffered I/O**, while slashing foreground task interference by **96.9%** compared to existing tools.
* **Limitations:** The tool was evaluated exclusively on Linux ext4 systems and required elevated kernel-level tracing hooks. It lacked a lightweight diagnostic analyzer suitable for exploratory administrative profiling.
* **Scope for Improvement / Project Relevance:** Serves as direct theoretical justification for our project's approach: linking physical extent scatter with access-pattern weightings rather than evaluating fragmentation in isolation.

---

### Paper 3: File Fragmentation in Mobile Devices: Measurement, Evaluation, and Treatment
* **Full Citation:** C. Ji, L.-P. Chang, S. S. Hahn, S. Lee, R. Pan, L. Shi, J. Kim, and C. J. Xue, "File Fragmentation in Mobile Devices: Measurement, Evaluation, and Treatment," *IEEE Transactions on Mobile Computing*, vol. 18, no. 9, pp. 2062–2076, Sept. 2019, doi: 10.1109/TMC.2018.2871146.
* **Problem Addressed:** Users commonly observe that smart mobile devices become sluggish over prolonged usage. The authors conducted an empirical study to determine whether file system fragmentation on mobile flash storage is the primary contributor to this degradation.
* **Proposed Methodology:** Using reproducible user-interface (UI) script replays, the authors aged Android file systems across months of simulated usage, tracking ext4 and F2FS extent structures and measuring I/O latency on mobile flash controllers.
* **Key Findings:** SQLite database files (which underpin messaging, contacts, and browser histories) experience the most severe fragmentation. Because SQLite dynamically expands by appending 4 KB pages one at a time, the ext4 delayed allocation mechanism fails to assign contiguous extents. This fragmentation causes drastic read latency inflation and application launch stutter.
* **Limitations:** The paper focused primarily on mobile Android architectures (eMMC/UFS) and proposed defragmentation strategies that still incur flash write cycles.
* **Scope for Improvement / Project Relevance:** Proves that small-chunk file updates are the primary generator of file fragmentation in modern operating systems. It provides the empirical benchmark model for our project's synthetic storage aging engine.

---

### Synthesis and Research Gap
While existing literature emphasizes complex defragmentation algorithms (AAD) or hardware/firmware modifications (Fraggle), there is a distinct lack of a **lightweight, non-intrusive, cross-platform File Fragmentation Analyzer** that:
1. Directly inspects kernel extent trees without touching file data payloads.
2. Formulates normalized mathematical metrics combining extent count, cluster count, and physical LBA dispersal.
3. Provides visual storage layout heatmaps and defragmentation advisories to help administrators and operating systems make informed decisions.

---

## 7. Proposed Methodology

### System Architecture
The proposed File Fragmentation Analyzer (FFA) is organized into four modular layers:

```
+-------------------------------------------------------------------------------+
|                       USER INTERFACE & REPORTING LAYER                        |
|  - Interactive Command Line Interface (Rich / Curses)                         |
|  - Standalone HTML5 / SVG Diagnostic Visualization Dashboard                  |
|  - Automated Storage Health & Defragmentation Advisory Report                 |
+-------------------------------------------------------------------------------+
                                        │
+---------------------------------------▼---------------------------------------+
|                           METRICS & ANALYSIS ENGINE                           |
|  - Extent Parser & Discontinuity Detector                                     |
|  - Normalized Fragmentation Index (FI) Calculator                             |
|  - Average Extent Size (AES) & LBA Dispersal Factor (LDF) Engine              |
+-------------------------------------------------------------------------------+
                                        │
+---------------------------------------▼---------------------------------------+
|                      OS KERNEL VFS INTERFACE ABSTRACTION                      |
|  [Linux Platform]:                                                            |
|    - sys_ioctl with FS_IOC_FIEMAP flag                                        |
|    - Queries ext4 / XFS / Btrfs Inode Extent B-Tree directly                  |
|  [Windows Platform]:                                                          |
|    - Win32 DeviceIoControl with FSCTL_GET_RETRIEVAL_POINTERS                  |
|    - Queries NTFS Master File Table (MFT) non-resident attribute data         |
+-------------------------------------------------------------------------------+
                                        │
+---------------------------------------▼---------------------------------------+
|                    PHYSICAL STORAGE MEDIA & FILE SYSTEMS                      |
|  - Ext4 / F2FS / XFS (Linux) | NTFS / ReFS (Windows)                           |
|  - NVMe SSD / SATA SSD / Flash Memory / Virtual Block Devices                 |
+-------------------------------------------------------------------------------+
```

### Execution Pipeline Workflow
1. **Target Identification & Handle Acquisition:** The analyzer accepts a file path or directory tree. It opens the target file with non-exclusive, read-only permissions (`FILE_FLAG_BACKUP_SEMANTICS` on Windows; `O_RDONLY | O_NONBLOCK` on Linux) to guarantee zero interference with running applications.
2. **Kernel Extent Ingestion:**
   - On **Linux**, the tool allocates a `struct fiemap` buffer and invokes `ioctl(fd, FS_IOC_FIEMAP, &map)`. The Linux VFS retrieves the extent array without loading file blocks into the page cache.
   - On **Windows**, the tool passes `STARTING_VCN_INPUT_BUFFER` to `DeviceIoControl` with `FSCTL_GET_RETRIEVAL_POINTERS`, retrieving the `RETRIEVAL_POINTERS_BUFFER` mapping Virtual Cluster Numbers (VCNs) to Logical Cluster Numbers (LCNs).
3. **Metric Computation:**
   - **Fragmentation Index ($FI$):**
     $$FI = \frac{E - 1}{\max(1, C - 1)}$$
     *(where $E$ = extent count, $C$ = total allocated clusters)*
   - **Average Extent Size ($AES$):**
     $$AES = \frac{C}{E} \quad \text{(Clusters)}$$
   - **LBA Dispersal Factor ($LDF$):**
     $$LDF = \frac{1}{E-1} \sum_{i=1}^{E-1} \left| \text{LBA}_{i+1}^{\text{start}} - \text{LBA}_i^{\text{end}} \right|$$
4. **Heatmap Generation & Advisory:** The tool renders a normalized block distribution heatmap and generates a diagnostic advisory report (Excellent, Moderate, High, Critical).

---

## 8. Expected Outcomes
1. **High-Performance Diagnostic Utility:** A standalone executable that scans and analyzes files of arbitrary size in under 50 milliseconds with negligible CPU overhead.
2. **Empirical Performance Profiling:** Experimental quantification demonstrating a 20% to 45% drop in read throughput and significant increases in $P_{99}$ latency for files with $FI > 0.40$ on modern SSDs.
3. **Visual Storage Mapping:** Intuitive ASCII and graphical heatmaps displaying physical extent scattering across logical block space.
4. **Automated Diagnostic Reports:** Comprehensive JSON/CSV export capabilities containing extent details, metric scores, and intelligent defragmentation advisory flags.

---

## 9. Proposed Implementation Tools and Technologies
* **Core Languages:** C99 / C++20 (direct low-level OS kernel system calls) and Python 3.10+ (analytical metric processing, CLI, bindings).
* **Operating Systems:** Ubuntu Linux 24.04 LTS (kernel 6.8+, ext4/F2FS file systems) and Microsoft Windows 11 (NTFS).
* **Kernel & Storage APIs:**
  * Linux: `sys/ioctl.h`, `linux/fiemap.h`, `linux/fs.h`.
  * Windows: `windows.h`, `winioctl.h` (`FSCTL_GET_RETRIEVAL_POINTERS`).
* **Benchmarking & Simulation Suite:**
  * **FIO (Flexible I/O Tester):** Rigorous micro-benchmarking of Direct I/O and Buffered I/O throughput, IOPS, and tail latency.
  * **Python Aging Simulator:** Multi-threaded file create/append/truncate churn engine simulating real-world database fragmentation.
* **Visualization & Reporting:** Python `Rich` terminal library, HTML5 Canvas / SVG dashboard generator.

---

## 10. References in IEEE Format
```
[1] W. Huang, H. Wu, S. Bai, J. Zhou, T. Zhang, and F. Wu, "Fraggle: Reducing File Fragmentation on DRAM-Less SSD," IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems, vol. 45, no. 3, pp. 1262–1275, Mar. 2026, doi: 10.1109/TCAD.2025.3508119.

[2] Y. Cheng, H. Zhong, B. Liu, Y. Chen, W. Gao, Q. Zhou, and G. Ye, "Access-Aware Defragmenter: File Defragmentation Tool Based on File Access Pattern," IEEE Transactions on Computers, vol. PP, no. 99, pp. 1–13, Oct. 2026 (Early Access), doi: 10.1109/TC.2026.3478912.

[3] C. Ji, L.-P. Chang, S. S. Hahn, S. Lee, R. Pan, L. Shi, J. Kim, and C. J. Xue, "File Fragmentation in Mobile Devices: Measurement, Evaluation, and Treatment," IEEE Transactions on Mobile Computing, vol. 18, no. 9, pp. 2062–2076, Sept. 2019, doi: 10.1109/TMC.2018.2871146.

[4] A. Silberschatz, P. B. Galvin, and G. Gagne, Operating System Concepts, 10th ed. Hoboken, NJ, USA: Wiley, 2018.

[5] R. Love, Linux Kernel Development, 3rd ed. Upper Saddle River, NJ, USA: Addison-Wesley, 2010.
```
