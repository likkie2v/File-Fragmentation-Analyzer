"""
===============================================================================
FILE FRAGMENTATION ANALYZER (FFA) - INTERACTIVE GRAPHICAL DISK MAP & GUI
===============================================================================
Course: Operating Systems Mini Project (2026)
Department: Electronics & Communication Engineering
Team Members:
  - Likhith V (USN: 1NT24EC071)
  - Kushal K  (USN: 1NT24EC070)

Description:
  Interactive Tkinter GUI application providing:
    1. Spatial Block Heatmap (Color-coded physical cluster allocation grid).
    2. Real-time telemetry dashboard (FI %, RAF, LDF, Inode Bloat, Scan Latency).
    3. Storage physics degradation model (HDD seeks vs SSD FTL wear & WAF).
    4. One-click Synthetic Aging Churn Test & Defragmentation Advisory.
    5. Exportable diagnostic audit reports (HTML5 & CSV).
===============================================================================
"""

import os
import sys
import math
import time
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import List, Optional

# Local imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core_analyzer import FileFragmentationAnalyzer, Extent, DiagnosticMetrics
from aging_workload_generator import StorageAgingEngine

class FileFragmentationAnalyzerGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("File Fragmentation Analyzer (FFA) — OS Mini Project 2026")
        self.root.geometry("1180x820")
        self.root.minsize(1050, 720)

        self.analyzer = FileFragmentationAnalyzer()
        self.current_metrics: Optional[DiagnosticMetrics] = None
        self.current_extents: List[Extent] = []

        # Color palette (Modern Dark / Cyber-Academic Theme)
        self.colors = {
            "bg": "#12151C",
            "panel": "#1B202B",
            "card": "#232A38",
            "border": "#2E384D",
            "text": "#E2E8F0",
            "subtext": "#94A3B8",
            "accent": "#38BDF8",       # Sky Blue
            "accent_purple": "#A855F7",# Inode metadata
            "green": "#22C55E",        # Contiguous extent
            "orange": "#F97316",       # Fragmented extent
            "red": "#EF4444",          # Severe gap / seek jump
            "grey_unallocated": "#2A3242"
        }

        self.root.configure(bg=self.colors["bg"])
        self._setup_styles()
        self._build_ui()

        # Load default demo state
        self._run_simulated_scan(fs_type="EXT4", clusters=384, extents=14)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background=self.colors["bg"])
        style.configure("Panel.TFrame", background=self.colors["panel"])
        style.configure("Card.TFrame", background=self.colors["card"], relief="solid", borderwidth=1)

        style.configure("TLabel", background=self.colors["bg"], foreground=self.colors["text"], font=("Segoe UI", 10))
        style.configure("Sub.TLabel", background=self.colors["card"], foreground=self.colors["subtext"], font=("Segoe UI", 9))
        style.configure("Header.TLabel", background=self.colors["panel"], foreground=self.colors["accent"], font=("Segoe UI", 13, "bold"))
        style.configure("MetricVal.TLabel", background=self.colors["card"], foreground="#FFFFFF", font=("Segoe UI", 16, "bold"))

        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), background="#0284C7", foreground="#FFFFFF")
        style.map("Primary.TButton", background=[("active", "#0369A1")])

        style.configure("Secondary.TButton", font=("Segoe UI", 9), background=self.colors["card"], foreground=self.colors["text"])
        style.map("Secondary.TButton", background=[("active", self.colors["border"])])

        style.configure("Treeview",
                        background=self.colors["panel"],
                        foreground=self.colors["text"],
                        fieldbackground=self.colors["panel"],
                        rowheight=24,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading",
                        background=self.colors["card"],
                        foreground=self.colors["accent"],
                        font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#0284C7")])

    def _build_ui(self):
        # 1. Header Banner
        header = tk.Frame(self.root, bg=self.colors["panel"], height=65, relief="flat")
        header.pack(fill="x", side="top")

        title_lbl = tk.Label(header, text="SYSTEM PERFORMANCE & STORAGE ARCHITECTURE: FILE FRAGMENTATION ANALYZER",
                             bg=self.colors["panel"], fg=self.colors["accent"], font=("Segoe UI", 13, "bold"))
        title_lbl.pack(anchor="w", padx=18, pady=(8, 0))

        sub_lbl = tk.Label(header, text="Dept of ECE • Operating Systems Mini Project 2026 | Team: Likhith V (1NT24EC071) & Kushal K (1NT24EC070)",
                           bg=self.colors["panel"], fg=self.colors["subtext"], font=("Segoe UI", 9))
        sub_lbl.pack(anchor="w", padx=18, pady=(0, 8))

        # 2. Main Content Split
        main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        main_frame.pack(fill="both", expand=True, padx=12, pady=10)

        left_pane = tk.Frame(main_frame, bg=self.colors["bg"], width=340)
        left_pane.pack(side="left", fill="y", padx=(0, 10))

        right_pane = tk.Frame(main_frame, bg=self.colors["bg"])
        right_pane.pack(side="right", fill="both", expand=True)

        self._build_controls(left_pane)
        self._build_telemetry_cards(right_pane)
        self._build_heatmap_view(right_pane)
        self._build_extent_table(right_pane)

    def _build_controls(self, parent: tk.Frame):
        panel = tk.LabelFrame(parent, text=" Scan Controls & File Selection ",
                              bg=self.colors["panel"], fg=self.colors["accent"],
                              font=("Segoe UI", 10, "bold"), padx=12, pady=12)
        panel.pack(fill="x", pady=(0, 10))

        # Target file entry
        tk.Label(panel, text="Target File Path:", bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w")
        self.entry_path = tk.Entry(panel, bg=self.colors["card"], fg="#FFFFFF", insertbackground="#FFF", font=("Segoe UI", 9))
        self.entry_path.pack(fill="x", pady=4)
        self.entry_path.insert(0, os.path.abspath(__file__))

        btn_box = tk.Frame(panel, bg=self.colors["panel"])
        btn_box.pack(fill="x", pady=4)

        btn_browse = tk.Button(btn_box, text="Browse File...", bg=self.colors["card"], fg=self.colors["text"],
                               relief="groove", command=self._browse_file)
        btn_browse.pack(side="left", fill="x", expand=True, padx=(0, 4))

        btn_scan = tk.Button(btn_box, text="▶ Run Scan", bg="#0284C7", fg="#FFFFFF",
                             font=("Segoe UI", 9, "bold"), relief="raised", command=self._on_scan_clicked)
        btn_scan.pack(side="right", fill="x", expand=True, padx=(4, 0))

        # Cross-filesystem simulation panel
        sim_panel = tk.LabelFrame(parent, text=" Cross-FS Architecture Simulator ",
                                  bg=self.colors["panel"], fg=self.colors["accent"],
                                  font=("Segoe UI", 10, "bold"), padx=12, pady=12)
        sim_panel.pack(fill="x", pady=5)

        tk.Label(sim_panel, text="Target File System:", bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w")
        self.fs_var = tk.StringVar(value="EXT4")
        fs_combo = ttk.Combobox(sim_panel, textvariable=self.fs_var, values=["EXT4", "FAT32", "F2FS", "NTFS"], state="readonly")
        fs_combo.pack(fill="x", pady=3)

        tk.Label(sim_panel, text="Total File Clusters:", bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w", pady=(5, 0))
        self.scale_clusters = tk.Scale(sim_panel, from_=64, to=1024, orient="horizontal",
                                       bg=self.colors["panel"], fg=self.colors["text"], highlightthickness=0)
        self.scale_clusters.set(256)
        self.scale_clusters.pack(fill="x")

        tk.Label(sim_panel, text="Fragmented Extents (E_actual):", bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w", pady=(5, 0))
        self.scale_extents = tk.Scale(sim_panel, from_=1, to=32, orient="horizontal",
                                      bg=self.colors["panel"], fg=self.colors["text"], highlightthickness=0)
        self.scale_extents.set(12)
        self.scale_extents.pack(fill="x")

        btn_sim = tk.Button(sim_panel, text="⚡ Simulate File System Allocation", bg="#0D9488", fg="#FFFFFF",
                            font=("Segoe UI", 9, "bold"), command=self._on_simulate_clicked)
        btn_sim.pack(fill="x", pady=8)

        # Aging and Export Tools
        tools_panel = tk.LabelFrame(parent, text=" Research Benchmarks & Export ",
                                    bg=self.colors["panel"], fg=self.colors["accent"],
                                    font=("Segoe UI", 10, "bold"), padx=12, pady=12)
        tools_panel.pack(fill="x", pady=5)

        btn_aging = tk.Button(tools_panel, text="🔬 Run Storage Aging Churn Test", bg="#7C3AED", fg="#FFFFFF",
                              font=("Segoe UI", 9, "bold"), command=self._run_aging_test)
        btn_aging.pack(fill="x", pady=4)

        btn_report = tk.Button(tools_panel, text="📄 Export Comprehensive Audit (HTML/CSV)", bg=self.colors["card"],
                               fg=self.colors["text"], command=self._export_report)
        btn_report.pack(fill="x", pady=4)

        # Status note
        self.lbl_status = tk.Label(parent, text="Status: Ready", bg=self.colors["bg"], fg=self.colors["subtext"],
                                   wraplength=300, justify="left", font=("Segoe UI", 9))
        self.lbl_status.pack(fill="x", pady=8)

    def _build_telemetry_cards(self, parent: tk.Frame):
        card_row = tk.Frame(parent, bg=self.colors["bg"])
        card_row.pack(fill="x", pady=(0, 10))

        # 4 Telemetry Metrics Cards
        self.card_fi = self._create_metric_card(card_row, "Fragmentation Index (FI)", "0.0%", "Optimal: 0%")
        self.card_fi.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.card_raf = self._create_metric_card(card_row, "Read Amplification (RAF)", "1.00x", "IEEE TIT 2025")
        self.card_raf.pack(side="left", fill="both", expand=True, padx=3)

        self.card_seek = self._create_metric_card(card_row, "HDD Seek Penalty", "0.0 ms", "Throughput: 180 MB/s")
        self.card_seek.pack(side="left", fill="both", expand=True, padx=3)

        self.card_ftl = self._create_metric_card(card_row, "SSD FTL Wear Risk", "LOW", "WAF: 1.0x (HMB: 0%)")
        self.card_ftl.pack(side="left", fill="both", expand=True, padx=(6, 0))

    def _create_metric_card(self, parent: tk.Frame, title: str, default_val: str, default_sub: str):
        card = tk.Frame(parent, bg=self.colors["card"], relief="solid", borderwidth=1, padx=10, pady=8)
        lbl_t = tk.Label(card, text=title, bg=self.colors["card"], fg=self.colors["subtext"], font=("Segoe UI", 9))
        lbl_t.pack(anchor="w")

        lbl_v = tk.Label(card, text=default_val, bg=self.colors["card"], fg="#FFFFFF", font=("Segoe UI", 16, "bold"))
        lbl_v.pack(anchor="w", pady=2)
        card.value_label = lbl_v

        lbl_s = tk.Label(card, text=default_sub, bg=self.colors["card"], fg=self.colors["accent"], font=("Segoe UI", 8))
        lbl_s.pack(anchor="w")
        card.sub_label = lbl_s

        return card

    def _build_heatmap_view(self, parent: tk.Frame):
        frame = tk.LabelFrame(parent, text=" Spatial Block Heatmap (Physical Extent Allocation) ",
                              bg=self.colors["panel"], fg=self.colors["accent"],
                              font=("Segoe UI", 10, "bold"), padx=10, pady=8)
        frame.pack(fill="x", pady=(0, 10))

        # Canvas for cluster map
        self.canvas_width = 780
        self.canvas_height = 110
        self.canvas = tk.Canvas(frame, width=self.canvas_width, height=self.canvas_height,
                                bg="#0E121A", highlightthickness=1, highlightbackground=self.colors["border"])
        self.canvas.pack(fill="x", pady=4)

        # Legend
        leg_frame = tk.Frame(frame, bg=self.colors["panel"])
        leg_frame.pack(fill="x", pady=2)

        self._add_legend_item(leg_frame, self.colors["green"], "Contiguous Extents (Optimal)")
        self._add_legend_item(leg_frame, self.colors["orange"], "Fragmented Extents (Scatter)")
        self._add_legend_item(leg_frame, self.colors["accent_purple"], "Inode Tree Bloat (eh_depth >= 1)")
        self._add_legend_item(leg_frame, self.colors["grey_unallocated"], "Free Cluster Space")

    def _add_legend_item(self, parent: tk.Frame, color: str, text: str):
        box = tk.Frame(parent, bg=self.colors["panel"])
        box.pack(side="left", padx=8)
        lbl_c = tk.Label(box, text="  ", bg=color, width=2)
        lbl_c.pack(side="left", padx=2)
        lbl_t = tk.Label(box, text=text, bg=self.colors["panel"], fg=self.colors["subtext"], font=("Segoe UI", 8))
        lbl_t.pack(side="left")

    def _build_extent_table(self, parent: tk.Frame):
        table_frame = tk.LabelFrame(parent, text=" Detailed Kernel Extent Mapping Table ",
                                    bg=self.colors["panel"], fg=self.colors["accent"],
                                    font=("Segoe UI", 10, "bold"), padx=8, pady=8)
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "offset", "lba", "length", "contig", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)

        self.tree.heading("id", text="Extent #")
        self.tree.heading("offset", text="Logical Offset (Clusters)")
        self.tree.heading("lba", text="Physical LBA / LCN")
        self.tree.heading("length", text="Length (Clusters)")
        self.tree.heading("contig", text="Contiguity")
        self.tree.heading("status", text="Hardware Impact")

        self.tree.column("id", width=70, anchor="center")
        self.tree.column("offset", width=140, anchor="center")
        self.tree.column("lba", width=150, anchor="center")
        self.tree.column("length", width=120, anchor="center")
        self.tree.column("contig", width=110, anchor="center")
        self.tree.column("status", width=170, anchor="w")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _browse_file(self):
        f = filedialog.askopenfilename()
        if f:
            self.entry_path.delete(0, tk.END)
            self.entry_path.insert(0, f)
            self._on_scan_clicked()

    def _on_scan_clicked(self):
        target = self.entry_path.get().strip()
        if not target or not os.path.exists(target):
            messagebox.showwarning("File Missing", "Target file does not exist. Running simulation instead.")
            self._run_simulated_scan()
            return

        self.lbl_status.config(text=f"Scanning kernel extents: {os.path.basename(target)}...")
        self.root.update_idletasks()

        metrics, extents = self.analyzer.analyze(target, simulate=False)
        self._update_display(metrics, extents)

    def _on_simulate_clicked(self):
        fs = self.fs_var.get()
        c = self.scale_clusters.get()
        e = self.scale_extents.get()
        self._run_simulated_scan(fs_type=fs, clusters=c, extents=e)

    def _run_simulated_scan(self, fs_type: str = "EXT4", clusters: int = 256, extents: int = 12):
        self.lbl_status.config(text=f"Generating {fs_type} allocation simulation...")
        metrics, extents = self.analyzer.analyze(
            filepath="",
            simulate=True,
            sim_clusters=clusters,
            sim_extents=extents,
            sim_fs=fs_type
        )
        self._update_display(metrics, extents)

    def _update_display(self, metrics: DiagnosticMetrics, extents: List[Extent]):
        self.current_metrics = metrics
        self.current_extents = extents

        # 1. Update Telemetry Cards
        # FI
        fi_val = f"{metrics.fragmentation_index:.1f}%"
        self.card_fi.value_label.config(
            text=fi_val,
            fg=self.colors["green"] if metrics.fragmentation_index < 20 else
               self.colors["orange"] if metrics.fragmentation_index < 60 else self.colors["red"]
        )
        self.card_fi.sub_label.config(text=f"Health: {metrics.health_status}")

        # RAF
        raf_val = f"{metrics.read_amplification_factor:.2f}x"
        self.card_raf.value_label.config(text=raf_val)
        self.card_raf.sub_label.config(text=f"Extents: {metrics.actual_extents} (Ideal: {metrics.optimal_extents})")

        # Seek Penalty
        seek_val = f"{metrics.estimated_hdd_seek_latency_ms:.1f} ms"
        self.card_seek.value_label.config(text=seek_val)
        self.card_seek.sub_label.config(text=f"Est. Throughput: {metrics.predicted_hdd_throughput_mb_s} MB/s")

        # SSD FTL
        self.card_ftl.value_label.config(
            text=metrics.ssd_ftl_wear_risk,
            fg=self.colors["green"] if metrics.ssd_ftl_wear_risk == "LOW" else
               self.colors["orange"] if metrics.ssd_ftl_wear_risk == "MODERATE" else self.colors["red"]
        )
        self.card_ftl.sub_label.config(text=f"WAF: {metrics.ssd_ftl_write_amplification}x (HMB Thrash: {metrics.dramless_hmb_eviction_prob * 100:.0f}%)")

        # 2. Render Heatmap Canvas
        self._render_heatmap(metrics, extents)

        # 3. Populate Extent Table
        self.tree.delete(*self.tree.get_children())
        for ext in extents[:100]:  # Cap at 100 in GUI for smoothness
            contig_text = "Contiguous" if ext.is_contiguous else "DISJOINT GAP"
            status_text = "Sequential Streaming" if ext.is_contiguous else "Mechanical Seek / FTL Cache Miss"
            item_id = self.tree.insert("", "end", values=(
                f"#{ext.extent_id}",
                f"{ext.logical_offset:,}",
                f"{ext.physical_lba:,}",
                f"{ext.length:,}",
                contig_text,
                status_text
            ))

        # Status Update
        target_check = "PASSED (<50ms)" if metrics.target_overhead_met else "EXCEEDED"
        self.lbl_status.config(
            text=f"Scanned {metrics.total_clusters:,} clusters across {metrics.actual_extents} extents in {metrics.scan_overhead_ms:.2f}ms [{target_check}].\n"
                 f"Advisory: {metrics.defrag_recommendation}"
        )

    def _render_heatmap(self, metrics: DiagnosticMetrics, extents: List[Extent]):
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        if width <= 10:
            width = self.canvas_width
        height = self.canvas_height

        total_clusters = max(1, metrics.total_clusters)
        cols = 48
        rows = 4
        total_blocks = cols * rows

        block_w = (width - 20) / cols
        block_h = (height - 20) / rows

        # Map each grid cell to cluster allocation
        extent_idx = 0
        current_cluster_in_extent = 0

        for r in range(rows):
            for c in range(cols):
                cell_id = r * cols + c
                cluster_mapped = int((cell_id / total_blocks) * total_clusters)

                # Determine extent owning this cluster
                fill_color = self.colors["grey_unallocated"]
                if extents:
                    curr_ext = None
                    cum = 0
                    for ext in extents:
                        if cum <= cluster_mapped < cum + ext.length:
                            curr_ext = ext
                            break
                        cum += ext.length

                    if curr_ext:
                        if metrics.inode_metadata_bloat and curr_ext.extent_id > 4 and curr_ext.extent_id % 3 == 0:
                            fill_color = self.colors["accent_purple"]  # Inode tree overhead
                        elif curr_ext.is_contiguous and curr_ext.extent_id == 1:
                            fill_color = self.colors["green"]
                        elif curr_ext.is_contiguous:
                            fill_color = "#34D399"
                        else:
                            fill_color = self.colors["orange"] if curr_ext.extent_id % 2 == 0 else self.colors["red"]

                x0 = 10 + c * block_w
                y0 = 10 + r * block_h
                x1 = x0 + block_w - 2
                y1 = y0 + block_h - 2

                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill_color, outline="#161B22")

    def _run_aging_test(self):
        self.lbl_status.config(text="Executing controlled storage aging workload (SQLite pattern)...")
        self.root.update_idletasks()

        engine = StorageAgingEngine()
        try:
            exp = engine.run_comparative_experiment()
            aged_metrics = exp["aged"]["metrics"]
            p_ext = exp["pristine"]["metrics"]["actual_extents"]
            a_ext = aged_metrics["actual_extents"]
            fi = aged_metrics["fragmentation_index"]
            raf = aged_metrics["read_amplification_factor"]

            msg = (
                f"Storage Aging Workload Completed Successfully!\n\n"
                f"• Pristine File Extents : {p_ext} (Optimal)\n"
                f"• Aged Workload Extents : {a_ext} (High Scatter)\n"
                f"• Fragmentation Index   : {fi}%\n"
                f"• Read Amplification    : {raf}x (Cassuto et al. 2025)\n"
                f"• Predicted Seek Delay  : +{aged_metrics['estimated_hdd_seek_latency_ms']:.1f} ms\n"
                f"• SSD FTL Write Amplif. : {aged_metrics['ssd_ftl_write_amplification']}x\n\n"
                f"Loading aged extent distribution into GUI..."
            )
            messagebox.showinfo("Storage Aging Verification", msg)
            self._run_simulated_scan(fs_type="EXT4", clusters=256, extents=a_ext)
        finally:
            engine.cleanup()

    def _export_report(self):
        if not self.current_metrics:
            messagebox.showwarning("No Data", "No analysis data to export. Please run a scan first.")
            return

        out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
        os.makedirs(out_dir, exist_ok=True)

        base_name = f"ffa_audit_{int(time.time())}"
        csv_path = os.path.join(out_dir, f"{base_name}.csv")
        html_path = os.path.join(out_dir, f"{base_name}.html")

        # 1. Export CSV
        with open(csv_path, "w", encoding="utf-8") as f:
            f.write("extent_id,logical_offset_clusters,physical_lba,length_clusters,is_contiguous\n")
            for e in self.current_extents:
                f.write(f"{e.extent_id},{e.logical_offset},{e.physical_lba},{e.length},{e.is_contiguous}\n")

        # 2. Export HTML5 Dashboard
        m = self.current_metrics
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>File Fragmentation Analyzer Audit Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #0F172A; color: #F8FAFC; margin: 40px; }}
        h1 {{ color: #38BDF8; border-bottom: 2px solid #334155; padding-bottom: 12px; }}
        .badge {{ background: #1E293B; border-left: 4px solid #38BDF8; padding: 12px 18px; margin: 20px 0; border-radius: 4px; }}
        .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 24px 0; }}
        .card {{ background: #1E293B; padding: 18px; border-radius: 8px; border: 1px solid #334155; }}
        .card h3 {{ margin: 0; font-size: 13px; color: #94A3B8; text-transform: uppercase; }}
        .card p {{ margin: 6px 0 0 0; font-size: 24px; font-weight: bold; color: #F1F5F9; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 24px; }}
        th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid #334155; font-size: 13px; }}
        th {{ background: #1E293B; color: #38BDF8; }}
        tr:hover {{ background: #1E293B; }}
    </style>
</head>
<body>
    <h1>File Fragmentation Analyzer — Diagnostic Storage Report</h1>
    <div class="badge">
        <strong>Operating Systems Mini Project (2026)</strong> | Dept of Electronics & Communication Engineering<br>
        <strong>Team Members:</strong> Likhith V (1NT24EC071) & Kushal K (1NT24EC070)<br>
        <strong>Target:</strong> {m.filepath} | <strong>File System:</strong> {m.filesystem_type}
    </div>

    <div class="grid">
        <div class="card">
            <h3>Fragmentation Index (FI)</h3>
            <p style="color: {'#22C55E' if m.fragmentation_index < 20 else '#F97316' if m.fragmentation_index < 60 else '#EF4444'};">{m.fragmentation_index}%</p>
        </div>
        <div class="card">
            <h3>Read Amplification (RAF)</h3>
            <p>{m.read_amplification_factor}x</p>
        </div>
        <div class="card">
            <h3>HDD Seek Delay</h3>
            <p>{m.estimated_hdd_seek_latency_ms} ms</p>
        </div>
        <div class="card">
            <h3>SSD FTL Wear Risk</h3>
            <p>{m.ssd_ftl_wear_risk} (WAF: {m.ssd_ftl_write_amplification}x)</p>
        </div>
    </div>

    <h2>Mathematical & Kernel Metrics</h2>
    <ul>
        <li><strong>Physical Extents Mapped:</strong> {m.actual_extents} (Theoretical Optimal: {m.optimal_extents})</li>
        <li><strong>Total Clusters:</strong> {m.total_clusters:,} (Cluster Size: {m.cluster_size_bytes:,} bytes)</li>
        <li><strong>Inode Extent Tree Depth:</strong> {m.inode_extent_tree_depth} ({'Spilled into auxiliary B-tree blocks' if m.inode_metadata_bloat else 'Inline Inode Header'})</li>
        <li><strong>Mean Physical LBA Dispersal Gap:</strong> {m.lba_dispersal_factor:,} sectors</li>
        <li><strong>Predicted HDD Throughput:</strong> {m.predicted_hdd_throughput_mb_s} MB/s (Baseline: 180.0 MB/s)</li>
        <li><strong>Kernel Scan Overhead:</strong> {m.scan_overhead_ms} ms (&lt; 50 ms Requirement: {'PASSED' if m.target_overhead_met else 'FAILED'})</li>
        <li><strong>Defragmentation Advisory:</strong> {m.defrag_recommendation}</li>
    </ul>

    <h2>First 50 Physical Extents</h2>
    <table>
        <thead>
            <tr><th>Extent #</th><th>Logical Offset (Clusters)</th><th>Physical LBA/LCN</th><th>Length (Clusters)</th><th>Contiguity</th></tr>
        </thead>
        <tbody>
            {"".join([f"<tr><td>#{e.extent_id}</td><td>{e.logical_offset:,}</td><td>{e.physical_lba:,}</td><td>{e.length:,}</td><td>{'Contiguous' if e.is_contiguous else '<span style=\"color:#EF4444;\">DISJOINT GAP</span>'}</td></tr>" for e in self.current_extents[:50]])}
        </tbody>
    </table>
</body>
</html>"""

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        messagebox.showinfo("Audit Export Completed",
                            f"Diagnostic audit reports generated successfully:\n\n1. CSV: {csv_path}\n2. HTML: {html_path}")


def launch_gui():
    root = tk.Tk()
    app = FileFragmentationAnalyzerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
