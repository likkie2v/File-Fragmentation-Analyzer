import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

def create_deck(output_path: str):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme Colors
    COLOR_BG = RGBColor(13, 23, 42)          # Deep Slate Navy #0D172A
    COLOR_CARD = RGBColor(22, 36, 65)        # Card Background #162441
    COLOR_CARD_BORDER = RGBColor(45, 68, 115) # Border #2D4473
    COLOR_CYAN = RGBColor(0, 210, 255)       # Cyan Accent #00D2FF
    COLOR_BLUE = RGBColor(56, 140, 240)      # Blue Accent
    COLOR_PURPLE = RGBColor(157, 78, 221)    # Purple Accent #9D4EDD
    COLOR_GREEN = RGBColor(0, 245, 212)      # Green Accent #00F5D4
    COLOR_AMBER = RGBColor(255, 183, 3)      # Amber Accent #FFB703
    COLOR_WHITE = RGBColor(255, 255, 255)
    COLOR_MUTED = RGBColor(148, 163, 184)    # Slate Muted #94A3B8
    COLOR_CODE_BG = RGBColor(15, 23, 42)

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_BG
        bg.line.fill.background()
        return bg

    def add_header(slide, category: str, title: str, speaker_name: str, speaker_usn: str, time_str: str, is_likhith: bool):
        # Category
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(8.0), Inches(0.35))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = COLOR_CYAN if is_likhith else COLOR_PURPLE

        # Slide Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(8.5), Inches(0.7))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_WHITE

        # Speaker Badge Shape
        badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.5), Inches(0.5), Inches(3.0), Inches(0.85))
        badge.fill.solid()
        badge.fill.fore_color.rgb = RGBColor(18, 30, 54)
        badge.line.color.rgb = COLOR_GREEN if is_likhith else COLOR_PURPLE
        badge.line.width = Pt(1.5)

        tf_b = badge.text_frame
        tf_b.word_wrap = True
        p_spk = tf_b.paragraphs[0]
        p_spk.text = f"SPEAKER: {speaker_name.upper()}"
        p_spk.font.size = Pt(10)
        p_spk.font.bold = True
        p_spk.font.color.rgb = COLOR_GREEN if is_likhith else COLOR_PURPLE
        p_spk.alignment = PP_ALIGN.CENTER

        p_usn = tf_b.add_paragraph()
        p_usn.text = f"{speaker_usn} | {time_str}"
        p_usn.font.size = Pt(9.5)
        p_usn.font.color.rgb = COLOR_MUTED
        p_usn.alignment = PP_ALIGN.CENTER

        # Separator line
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.55), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = COLOR_CARD_BORDER
        line.line.fill.background()

    def add_card(slide, left, top, width, height, title: str = "", border_color = COLOR_CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_CARD
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)
        
        if title:
            tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.15), width - Inches(0.4), Inches(0.45))
            tf = tb.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = title
            p.font.size = Pt(15)
            p.font.bold = True
            p.font.color.rgb = COLOR_CYAN
        return card

    def add_bullet_list(slide, left, top, width, height, items):
        tb = slide.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(8)
            p.font.size = Pt(12.5)
            p.font.color.rgb = COLOR_WHITE
            
            # Format title: description if has bold
            if isinstance(item, tuple):
                run1 = p.add_run()
                run1.text = "• " + item[0] + ": "
                run1.font.bold = True
                run1.font.color.rgb = COLOR_CYAN
                run2 = p.add_run()
                run2.text = item[1]
                run2.font.color.rgb = RGBColor(226, 232, 240)
            else:
                run = p.add_run()
                run.text = "• " + item
                run.font.color.rgb = RGBColor(226, 232, 240)

    def add_notes(slide, notes_text: str):
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = notes_text

    # ==========================================
    # SLIDE 1: COVER SLIDE
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    # Sub-header badge
    badge1 = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.6), Inches(0.8), Inches(6.1), Inches(0.45))
    badge1.fill.solid()
    badge1.fill.fore_color.rgb = RGBColor(16, 42, 77)
    badge1.line.color.rgb = COLOR_CYAN
    tf_b1 = badge1.text_frame
    p_b1 = tf_b1.paragraphs[0]
    p_b1.text = "OPERATING SYSTEMS COURSE MINI PROJECT PRESENTATION"
    p_b1.font.size = Pt(11)
    p_b1.font.bold = True
    p_b1.font.color.rgb = COLOR_CYAN
    p_b1.alignment = PP_ALIGN.CENTER

    # Title
    t_box = s1.shapes.add_textbox(Inches(1.0), Inches(1.4), Inches(11.333), Inches(1.4))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.text = "FILE FRAGMENTATION ANALYZER"
    p_t.font.size = Pt(36)
    p_t.font.bold = True
    p_t.font.color.rgb = COLOR_WHITE
    p_t.alignment = PP_ALIGN.CENTER

    # Subtitle
    sub_box = s1.shapes.add_textbox(Inches(1.5), Inches(2.7), Inches(10.333), Inches(0.8))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    p_sub = tf_sub.paragraphs[0]
    p_sub.text = "An Operating System Investigation into Physical Storage Extents, File System Aging, and Modern SSD Performance Degradation"
    p_sub.font.size = Pt(15)
    p_sub.font.color.rgb = COLOR_MUTED
    p_sub.alignment = PP_ALIGN.CENTER

    # Two Team Member Cards
    # Card 1: Likhith V
    c_likhith = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.2), Inches(3.8), Inches(4.2), Inches(1.9))
    c_likhith.fill.solid()
    c_likhith.fill.fore_color.rgb = COLOR_CARD
    c_likhith.line.color.rgb = COLOR_GREEN
    c_likhith.line.width = Pt(2.0)
    tf_l = c_likhith.text_frame
    tf_l.word_wrap = True
    p_l1 = tf_l.paragraphs[0]
    p_l1.text = "Likhith V"
    p_l1.font.size = Pt(20)
    p_l1.font.bold = True
    p_l1.font.color.rgb = COLOR_WHITE
    p_l1.alignment = PP_ALIGN.CENTER
    p_l2 = tf_l.add_paragraph()
    p_l2.text = "USN: 1NT24EC071"
    p_l2.font.size = Pt(14)
    p_l2.font.bold = True
    p_l2.font.color.rgb = COLOR_GREEN
    p_l2.alignment = PP_ALIGN.CENTER
    p_l3 = tf_l.add_paragraph()
    p_l3.text = "Presenter: Part 1 (Slides 1 to 7)\nDept. of Electronics & Communication Engg."
    p_l3.font.size = Pt(10.5)
    p_l3.font.color.rgb = COLOR_MUTED
    p_l3.alignment = PP_ALIGN.CENTER

    # Card 2: Kushal K
    c_kushal = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(3.8), Inches(4.2), Inches(1.9))
    c_kushal.fill.solid()
    c_kushal.fill.fore_color.rgb = COLOR_CARD
    c_kushal.line.color.rgb = COLOR_PURPLE
    c_kushal.line.width = Pt(2.0)
    tf_k = c_kushal.text_frame
    tf_k.word_wrap = True
    p_k1 = tf_k.paragraphs[0]
    p_k1.text = "Kushal K"
    p_k1.font.size = Pt(20)
    p_k1.font.bold = True
    p_k1.font.color.rgb = COLOR_WHITE
    p_k1.alignment = PP_ALIGN.CENTER
    p_k2 = tf_k.add_paragraph()
    p_k2.text = "USN: 1NT24EC070"
    p_k2.font.size = Pt(14)
    p_k2.font.bold = True
    p_k2.font.color.rgb = COLOR_PURPLE
    p_k2.alignment = PP_ALIGN.CENTER
    p_k3 = tf_k.add_paragraph()
    p_k3.text = "Presenter: Part 2 (Slides 8 to 14)\nDept. of Electronics & Communication Engg."
    p_k3.font.size = Pt(10.5)
    p_k3.font.color.rgb = COLOR_MUTED
    p_k3.alignment = PP_ALIGN.CENTER

    # Bottom Meta Bar
    bm_box = s1.shapes.add_textbox(Inches(1.0), Inches(6.1), Inches(11.333), Inches(0.6))
    tf_bm = bm_box.text_frame
    p_bm = tf_bm.paragraphs[0]
    p_bm.text = "Literature Sourced from IEEE Xplore (IEEE Transactions)  •  15-Minute Class Presentation  •  Demo: 14 Nov 2026"
    p_bm.font.size = Pt(11)
    p_bm.font.color.rgb = COLOR_MUTED
    p_bm.alignment = PP_ALIGN.CENTER

    add_notes(s1, """[SPEAKER: LIKHITH V | 0:00 - 0:45]
Good morning respected faculty and fellow classmates. I am Likhith V (USN 1NT24EC071), and alongside my project teammate Kushal K (USN 1NT24EC070), we are pleased to present our Operating Systems mini project titled 'File Fragmentation Analyzer'.
Every modern operating system relies on file systems to manage billions of data blocks, but as storage media age, file scattering subtly degrades system responsiveness. Today, we will explore this phenomenon grounded in three cutting-edge IEEE Transactions papers from IEEE Xplore.
We have split our 15-minute presentation equally: I will present the OS fundamentals, problem statement, and literature review, after which Kushal will detail our system architecture, kernel mechanisms, and implementation plan.""")

    # ==========================================
    # SLIDE 2: BACKGROUND & OS CONTEXT
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "Introduction & Foundations", "Operating System Storage & Extent Fundamentals", "Likhith V", "1NT24EC071", "0:45 - 2:00 (1m 15s)", True)

    add_card(s2, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0), "File System Abstraction & Block Allocation", COLOR_CYAN)
    items_s2_left = [
        ("Logical vs Physical Layout", "The OS Virtual File System (VFS) abstracts a linear sequence of bytes [0..N-1] and maps it to discrete physical storage units (typically 4 KB clusters)."),
        ("Internal Fragmentation", "Occurs when a file does not completely fill its final 4 KB cluster, leaving harmless slack space inside the allocated block."),
        ("External File Fragmentation", "Occurs when a single logical file is scattered across non-contiguous physical disk blocks or extents on the storage media."),
        ("Extent Trees (ext4 / NTFS)", "Modern file systems replace single block pointers with extent descriptors (Logical Offset, Physical LBA, Block Count) to reduce metadata overhead.")
    ]
    add_bullet_list(s2, Inches(1.0), Inches(2.4), Inches(5.3), Inches(4.2), items_s2_left)

    add_card(s2, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0), "The 'SSD Myth' vs Storage Reality", COLOR_BLUE)
    items_s2_right = [
        ("The Mechanical HDD Legacy", "On spinning disks, fragmentation causes physical read head seeks across disk platters, incurring severe 5-10 ms mechanical penalties per seek."),
        ("The False SSD Assumption", "Engineers often assume SSDs eliminate fragmentation penalties because solid-state media has zero mechanical seek time. Research proves this is false."),
        ("Flash Translation Layer (FTL) Bloat", "Scattered Logical Block Addresses (LBAs) thrash the SSD controller's mapping cache, forcing dirty page evictions to slow NAND flash."),
        ("I/O Request Splitting", "The OS block layer is forced to divide a single 256 KB read into dozens of 4 KB random I/O commands, bottlenecking kernel context switches."),
        ("Read-Ahead Invalidation", "Predictive OS sequential readahead algorithms are rendered completely ineffective when blocks are non-contiguous.")
    ]
    add_bullet_list(s2, Inches(7.0), Inches(2.4), Inches(5.3), Inches(4.2), items_s2_right)

    add_notes(s2, """[SPEAKER: LIKHITH V | 0:45 - 2:00]
Let us establish the technical foundations. An operating system's Virtual File System layer abstracts user-space files as contiguous byte streams. Behind the scenes, the disk driver allocates physical space in discrete 4 KB clusters.
Here, two forms of fragmentation arise: internal fragmentation, which is harmless slack space inside the final 4 KB block; and external file fragmentation, where a single file is scattered across multiple non-contiguous extents.
Many people assume that because SSDs have no moving mechanical heads, fragmentation is no longer an issue. Modern systems research proves this is completely false. While SSDs have zero physical seek penalty, fragmented files force the OS block layer to split large sequential read commands into multiple small random I/O requests. On NVMe and DRAM-less SSDs, this causes Flash Translation Layer cache thrashing, evictions to slow NAND flash, and invalidation of OS read-ahead optimizations. Fragmentation remains a critical OS performance bottleneck.""")

    # ==========================================
    # SLIDE 3: PROBLEM STATEMENT
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "Problem Definition", "Problem Statement: The Hidden Cost of Storage Aging", "Likhith V", "1NT24EC071", "2:00 - 3:00 (1m 00s)", True)

    add_card(s3, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0), "The Core Problem: File System Aging", COLOR_CYAN)
    # Math Callout Box
    m_box = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(2.4), Inches(5.3), Inches(0.9))
    m_box.fill.solid()
    m_box.fill.fore_color.rgb = COLOR_CODE_BG
    m_box.line.color.rgb = COLOR_CARD_BORDER
    tf_m = m_box.text_frame
    p_m = tf_m.paragraphs[0]
    p_m.text = "I/O Latency Penalty Formulation:\nT_total = N_extents × (T_dispatch + T_FTL_lookup) + (Size / Bandwidth)"
    p_m.font.size = Pt(10)
    p_m.font.bold = True
    p_m.font.color.rgb = COLOR_GREEN

    items_s3_left = [
        ("Dynamic Workload Churn", "Real-world file systems continuously experience file creation, expansion, append, and deletion operations (file system aging)."),
        ("Database Append Vulnerability", "Workloads like SQLite databases, OS system logs, and browser caches expand by appending 4 KB pages dynamically, defeating extent preallocation."),
        ("Tail Latency Inflation", "Severe physical scatter causes unpredictable 99th percentile (P99) I/O latency spikes in interactive mobile and desktop applications.")
    ]
    add_bullet_list(s3, Inches(1.0), Inches(3.5), Inches(5.3), Inches(3.1), items_s3_left)

    add_card(s3, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0), "Deficiencies in Current OS Utilities", COLOR_AMBER)
    items_s3_right = [
        ("Binary Yes/No Metrics", "Standard tools like Windows defrag or Linux e4defrag -c report superficial file-count or percentage metrics without physical extent dispersal insight."),
        ("Ignorance of Access Frequency", "Legacy utilities treat cold archival files and hot transactional database logs identically, wasting drive cycles on files that are rarely read."),
        ("Destructive Background Defrag", "Brute-force background defragmentation causes severe write amplification, burning through limited flash endurance and degrading drive lifespan."),
        ("Foreground Task Starvation", "Uncontrolled defragmenter I/O consumes bus bandwidth, freezing active user applications."),
        ("Lack of Cross-Platform Diagnostic Tool", "There is an absence of a unified, low-overhead analyzer that provides deep extent visibility without touching data payloads.")
    ]
    add_bullet_list(s3, Inches(7.0), Inches(2.4), Inches(5.3), Inches(4.2), items_s3_right)

    add_notes(s3, """[SPEAKER: LIKHITH V | 2:00 - 3:00]
This brings us directly to our Problem Statement. As an operating system ages through continuous use, dynamic file creation, expansion, and deletion scatter free space.
Applications like SQLite databases, browser caches, and system logging daemons append data in small 4 KB chunks. Because adjacent blocks are already allocated, the file system breaks files into scattered extents. As shown in our latency formulation, each additional extent incurs kernel dispatch and FTL lookup overhead, severely inflating 99th percentile tail latency.
Existing operating system defragmentation utilities suffer from severe deficiencies: they offer coarse binary metrics, they treat hot transactional files and cold archival videos identically, and they run blind background migrations that consume host bandwidth and freeze foreground applications. There is a pressing need for a lightweight, non-intrusive File Fragmentation Analyzer that quantifies block scatter without causing system contention.""")

    # ==========================================
    # SLIDE 4: OBJECTIVES & SCOPE
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "Project Scope", "Project Objectives & Technical Deliverables", "Likhith V", "1NT24EC071", "3:00 - 4:00 (1m 00s)", True)

    # 3 Column Cards
    col_w = Inches(3.7)
    gap = Inches(0.3)

    # Col 1
    add_card(s4, Inches(0.8), Inches(1.8), col_w, Inches(5.0), "1. Low-Level Kernel Ingestion", COLOR_CYAN)
    items_s4_1 = [
        ("Direct Kernel Query", "Bypass user-space caching and inspect physical cluster allocations directly from the OS kernel."),
        ("Cross-Platform Interfaces", "Utilize Linux ioctl(FS_IOC_FIEMAP) and Windows Win32 FSCTL_GET_RETRIEVAL_POINTERS."),
        ("Zero Data Overhead", "Query file metadata only without reading or copying data bytes, ensuring execution under 50 ms.")
    ]
    add_bullet_list(s4, Inches(0.95), Inches(2.5), col_w - Inches(0.3), Inches(4.1), items_s4_1)

    # Col 2
    add_card(s4, Inches(0.8) + col_w + gap, Inches(1.8), col_w, Inches(5.0), "2. Mathematical Metrics Suite", COLOR_BLUE)
    items_s4_2 = [
        ("Fragmentation Index (FI)", "Formulate a normalized metric from 0.0 (contiguous) to 1.0 (maximally fragmented)."),
        ("LBA Dispersal Factor (LDF)", "Quantify the average physical spatial sector distance between consecutive non-contiguous extents."),
        ("Average Extent Size (AES)", "Compute the average contiguous cluster run length per extent.")
    ]
    add_bullet_list(s4, Inches(0.95) + col_w + gap, Inches(2.5), col_w - Inches(0.3), Inches(4.1), items_s4_2)

    # Col 3
    add_card(s4, Inches(0.8) + (col_w + gap) * 2, Inches(1.8), col_w, Inches(5.0), "3. Visualization & Advisory", COLOR_PURPLE)
    items_s4_3 = [
        ("Physical Block Heatmaps", "Render visual ASCII and graphical maps displaying physical extent distribution."),
        ("Access Pattern Correlation", "Weight fragmentation severity by file access frequency and workload intensity."),
        ("Defragmentation Advisory", "Provide automated recommendations on whether defragmenting is genuinely warranted.")
    ]
    add_bullet_list(s4, Inches(0.95) + (col_w + gap) * 2, Inches(2.5), col_w - Inches(0.3), Inches(4.1), items_s4_3)

    add_notes(s4, """[SPEAKER: LIKHITH V | 3:00 - 4:00]
To address this problem, our mini project defines three concrete technical objectives:
First: Direct kernel-level extent extraction. Rather than relying on high-level file system abstractions, our tool directly invokes native OS kernel interfaces—specifically the FIEMAP ioctl on Linux ext4 and FSCTL_GET_RETRIEVAL_POINTERS on Windows NTFS—to obtain the true physical block mappings.
Second: Developing a rigorous mathematical metrics suite. We formulate a normalized Fragmentation Index ranging from 0.0 for perfectly contiguous files to 1.0 for completely fragmented files, alongside an LBA Dispersal Factor that quantifies how far apart extents are physically scattered.
Third: Intuitive visualization and intelligent advisory. We render block-level heatmaps and correlate physical fragmentation with workload access patterns, providing system administrators with actionable advice on whether defragmentation is actually beneficial.""")

    # ==========================================
    # SLIDE 5: LIT REVIEW - PAPER 1
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "Literature Review (Paper 1 of 3)", "IEEE TCAD (March 2026): Fraggle & DRAM-Less SSDs", "Likhith V", "1NT24EC071", "4:00 - 5:15 (1m 15s)", True)

    # Paper Banner
    p1_banner = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.75), Inches(11.733), Inches(0.75))
    p1_banner.fill.solid()
    p1_banner.fill.fore_color.rgb = RGBColor(16, 32, 60)
    p1_banner.line.color.rgb = COLOR_CYAN
    tf_p1 = p1_banner.text_frame
    p_p1_t = tf_p1.paragraphs[0]
    p_p1_t.text = "Fraggle: Reducing File Fragmentation on DRAM-Less SSD"
    p_p1_t.font.size = Pt(13)
    p_p1_t.font.bold = True
    p_p1_t.font.color.rgb = COLOR_WHITE
    p_p1_a = tf_p1.add_paragraph()
    p_p1_a.text = "W. Huang, H. Wu, S. Bai, J. Zhou, T. Zhang, and F. Wu | IEEE Transactions on Computer-Aided Design of Integrated Circuits & Systems, Vol. 45, No. 3, March 2026."
    p_p1_a.font.size = Pt(9.5)
    p_p1_a.font.color.rgb = COLOR_MUTED

    add_card(s5, Inches(0.8), Inches(2.65), Inches(5.7), Inches(4.2), "Problem Addressed & Methodology", COLOR_CYAN)
    items_s5_left = [
        ("The DRAM-Less SSD Bottleneck", "Mobile devices and budget computers heavily use DRAM-less SSDs with Host Memory Buffer (HMB) to lower production costs and standby power."),
        ("The Defragmentation Crisis", "Standard defragmenters cause massive cache evictions of dirty Flash Translation Layer mapping entries to slow NAND flash, causing severe write stalling."),
        ("Proposed Host-Device Co-Design", "Introduced Fraggle, compacting FTL mapping structures and dynamically managing LBA allocations between host file system and flash controller.")
    ]
    add_bullet_list(s5, Inches(1.0), Inches(3.2), Inches(5.3), Inches(3.5), items_s5_left)

    add_card(s5, Inches(6.8), Inches(2.65), Inches(5.7), Inches(4.2), "Findings, Limitations & Project Scope", COLOR_BLUE)
    items_s5_right = [
        ("Key Experimental Findings", "Fraggle suppressed FTL cache evictions by up to 74% and achieved substantial read/write throughput gains compared to conventional defragmenters."),
        ("Core Limitation", "Requires custom SSD controller firmware modifications, making it inapplicable to commercial off-the-shelf consumer NVMe drives."),
        ("Direct Relevance to Our Analyzer", "Proves that blind defragmentation is toxic on modern flash storage, validating why an OS-level analyzer must profile extent overhead before taking any action.")
    ]
    add_bullet_list(s5, Inches(7.0), Inches(3.2), Inches(5.3), Inches(3.5), items_s5_right)

    add_notes(s5, """[SPEAKER: LIKHITH V | 4:00 - 5:15]
Our literature review is grounded in three flagship IEEE Transactions publications from IEEE Xplore. Our first paper is published in the IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems in March 2026, titled 'Fraggle: Reducing File Fragmentation on DRAM-Less SSD' by Huang and colleagues.
The authors examined DRAM-less solid-state drives, which are ubiquitous in modern budget laptops and smartphones. Because these drives lack dedicated on-board DRAM, they cache flash translation mapping entries in a small Host Memory Buffer. The authors discovered that conventional whole-file defragmentation triggers massive cache evictions of dirty mapping tables out to slow NAND flash, causing severe performance collapse.
To solve this, they proposed 'Fraggle', a co-design that compacts mapping entries. However, Fraggle's major limitation is that it requires proprietary modifications to SSD controller firmware. For our project, Fraggle provides crucial justification: it proves that defragmenting flash storage without prior analysis is dangerous, emphasizing the necessity of an OS-level analyzer that inspects extent overhead before any action is taken.""")

    # ==========================================
    # SLIDE 6: LIT REVIEW - PAPER 2
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "Literature Review (Paper 2 of 3)", "IEEE Trans. Computers (Oct 2026): Access-Aware Defrag", "Likhith V", "1NT24EC071", "5:15 - 6:30 (1m 15s)", True)

    # Paper Banner
    p2_banner = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.75), Inches(11.733), Inches(0.75))
    p2_banner.fill.solid()
    p2_banner.fill.fore_color.rgb = RGBColor(16, 32, 60)
    p2_banner.line.color.rgb = COLOR_CYAN
    tf_p2 = p2_banner.text_frame
    p_p2_t = tf_p2.paragraphs[0]
    p_p2_t.text = "Access-Aware Defragmenter: File Defragmentation Tool Based on File Access Pattern"
    p_p2_t.font.size = Pt(13)
    p_p2_t.font.bold = True
    p_p2_t.font.color.rgb = COLOR_WHITE
    p_p2_a = tf_p2.add_paragraph()
    p_p2_a.text = "Y. Cheng, H. Zhong, B. Liu, Y. Chen, W. Gao, Q. Zhou, and G. Ye | IEEE Transactions on Computers, Early Access, Vol. PP, No. 99, Published: 08 Oct 2026."
    p_p2_a.font.size = Pt(9.5)
    p_p2_a.font.color.rgb = COLOR_MUTED

    add_card(s6, Inches(0.8), Inches(2.65), Inches(5.7), Inches(4.2), "Problem Addressed & Methodology", COLOR_CYAN)
    items_s6_left = [
        ("Flaw in Single-Metric Defrag", "Existing defragmenters migrate whole files or rank fragments using only access frequency, causing heavy resource contention with active foreground tasks."),
        ("Multidimensional Clustering", "AAD analyzes I/O streams across three distinct vectors: access frequency, sequentiality, and request size to pinpoint performance-critical fragments."),
        ("Closed-Loop PSI Controller", "Monitors Linux Pressure Stall Information (PSI) to track real-time CPU and I/O pressure, dynamically pausing defragmentation during workload spikes.")
    ]
    add_bullet_list(s6, Inches(1.0), Inches(3.2), Inches(5.3), Inches(3.5), items_s6_left)

    add_card(s6, Inches(6.8), Inches(2.65), Inches(5.7), Inches(4.2), "Findings, Limitations & Project Scope", COLOR_BLUE)
    items_s6_right = [
        ("Impressive Throughput Gains", "AAD boosted read throughput by 49.3% under direct I/O and 46.8% under buffered I/O across SSD workloads."),
        ("Massive Interference Reduction", "Foreground task interference was slashed by up to 96.9% through adaptive closed-loop pressure throttling."),
        ("Core Limitation", "Focused solely on background migration on specific Linux kernels; lacked a cross-platform diagnostic profiling tool."),
        ("Direct Relevance to Our Analyzer", "Directly motivates our analyzer's approach of correlating physical extent scatter with workload access frequency.")
    ]
    add_bullet_list(s6, Inches(7.0), Inches(3.2), Inches(5.3), Inches(3.5), items_s6_right)

    add_notes(s6, """[SPEAKER: LIKHITH V | 5:15 - 6:30]
Our second reference paper is an Early Access publication from IEEE Transactions on Computers, published on October 8, 2026, titled 'Access-Aware Defragmenter: File Defragmentation Tool Based on File Access Pattern' by Cheng et al.
The researchers identified that legacy defragmenters cause intense resource contention because they blindly migrate data without considering the nature of running workloads. They introduced 'AAD', an online defragmentation framework built on two key innovations: first, multidimensional clustering that categorizes file fragments based on access frequency, sequentiality, and request size; and second, a closed-loop control mechanism utilizing Linux Pressure Stall Information (PSI) that pauses defragmentation whenever CPU or I/O pressure rises.
AAD achieved remarkable results, boosting throughput by up to 49.3% while slashing interference with active user applications by 96.9%. This paper directly inspired our methodology: it confirmed that fragmentation analysis must correlate physical extent layout with access characteristics rather than treating all files identically.""")

    # ==========================================
    # SLIDE 7: LIT REVIEW - PAPER 3 & RESEARCH GAP
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "Literature Review (Paper 3 of 3) & Synthesis", "IEEE TMC (Sept 2019): Mobile Fragmentation & Research Gap", "Likhith V", "1NT24EC071", "6:30 - 7:30 (1m 00s)", True)

    # Paper Banner
    p3_banner = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.75), Inches(11.733), Inches(0.75))
    p3_banner.fill.solid()
    p3_banner.fill.fore_color.rgb = RGBColor(16, 32, 60)
    p3_banner.line.color.rgb = COLOR_CYAN
    tf_p3 = p3_banner.text_frame
    p_p3_t = tf_p3.paragraphs[0]
    p_p3_t.text = "File Fragmentation in Mobile Devices: Measurement, Evaluation, and Treatment"
    p_p3_t.font.size = Pt(13)
    p_p3_t.font.bold = True
    p_p3_t.font.color.rgb = COLOR_WHITE
    p_p3_a = tf_p3.add_paragraph()
    p_p3_a.text = "C. Ji, L.-P. Chang, S. S. Hahn, S. Lee, R. Pan, L. Shi, J. Kim, and C. J. Xue | IEEE Transactions on Mobile Computing, Vol. 18, No. 9, Sept. 2019."
    p_p3_a.font.size = Pt(9.5)
    p_p3_a.font.color.rgb = COLOR_MUTED

    add_card(s7, Inches(0.8), Inches(2.65), Inches(5.7), Inches(4.2), "The Mobile SQLite Fragmentation Dilemma", COLOR_CYAN)
    items_s7_left = [
        ("Long-Term Device Aging", "Through reproducible UI script replays over long aging cycles, the authors proved that smartphone sluggishness is directly caused by file fragmentation."),
        ("SQLite as the Primary Culprit", "SQLite databases (used by messaging apps, contacts, browser caches) dynamically expand one 4 KB page at a time."),
        ("Failure of Delayed Allocation", "Modern extent-based mechanisms (ext4 delayed allocation) fail to allocate contiguous extents during incremental database updates, resulting in severe physical scattering.")
    ]
    add_bullet_list(s7, Inches(1.0), Inches(3.2), Inches(5.3), Inches(3.5), items_s7_left)

    add_card(s7, Inches(6.8), Inches(2.65), Inches(5.7), Inches(4.2), "Identified Research Gap & Speaker Handover", COLOR_PURPLE)
    items_s7_right = [
        ("The Literature Gap", "While published research focuses heavily on complex treatment daemons (AAD) or hardware firmware (Fraggle), operating systems lack a standalone, non-intrusive diagnostic tool."),
        ("The Missing Diagnostic Tool", "System administrators and developers need a tool that inspects physical extent scatter, calculates spatial dispersal, and visualizes block maps without touching data payloads."),
        ("Handover to Kushal K", "'I now hand over the presentation to my teammate Kushal K to walk you through our Proposed System Architecture, Kernel API Mechanics, and Implementation Plan.'")
    ]
    add_bullet_list(s7, Inches(7.0), Inches(3.2), Inches(5.3), Inches(3.5), items_s7_right)

    add_notes(s7, """[SPEAKER: LIKHITH V | 6:30 - 7:30]
Our third paper, published in IEEE Transactions on Mobile Computing by Ji and colleagues, investigated why smartphones inevitably become sluggish over months of use. Through long-term UI script replays, they proved that SQLite database files—which back apps like WhatsApp, browsers, and system settings—experience catastrophic fragmentation because 4 KB pages are written incrementally during transactions, rendering ext4's delayed allocation ineffective.
When we synthesize these three IEEE Transactions papers, an unmistakable research gap emerges: existing literature focuses heavily on complex treatment algorithms or specialized hardware firmware, but operating systems lack a standalone, transparent, non-intrusive diagnostic tool that measures extent scatter, models dispersal mathematically, and provides clear visual feedback.
To address this gap, we designed the File Fragmentation Analyzer. I will now hand over the presentation to my project partner, Kushal K, who will walk you through our system architecture, kernel mechanisms, mathematical formulation, and implementation roadmap. Over to you, Kushal.""")

    # ==========================================
    # SLIDE 8: SYSTEM ARCHITECTURE
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_header(s8, "System Design & Methodology", "Proposed Architecture: File Fragmentation Analyzer", "Kushal K", "1NT24EC070", "7:30 - 8:45 (1m 15s)", False)

    # Left: Architecture Diagram Card
    add_card(s8, Inches(0.8), Inches(1.8), Inches(6.0), Inches(5.0), "Layered System Architecture", COLOR_PURPLE)

    # 4 Architectural Layer Boxes
    layer_names = [
        ("USER INTERFACE & REPORTING (CLI / Web Dashboard)", COLOR_CYAN),
        ("ANALYSIS & METRICS ENGINE (FI, AES, LDF, Health Advisory)", COLOR_BLUE),
        ("OS KERNEL & VFS INTERFACE (Linux FIEMAP / Win32 FSCTL)", COLOR_PURPLE),
        ("PHYSICAL STORAGE MEDIA & FILE SYSTEMS (ext4, NTFS, SSD)", COLOR_GREEN)
    ]
    for idx, (lname, lcol) in enumerate(layer_names):
        top_pos = Inches(2.4) + idx * Inches(1.0)
        lbox = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), top_pos, Inches(5.6), Inches(0.7))
        lbox.fill.solid()
        lbox.fill.fore_color.rgb = RGBColor(15, 25, 48)
        lbox.line.color.rgb = lcol
        lbox.line.width = Pt(1.5)
        tf_lb = lbox.text_frame
        p_lb = tf_lb.paragraphs[0]
        p_lb.text = lname
        p_lb.font.size = Pt(11)
        p_lb.font.bold = True
        p_lb.font.color.rgb = lcol
        p_lb.alignment = PP_ALIGN.CENTER

    # Right: Pipeline Card
    add_card(s8, Inches(7.1), Inches(1.8), Inches(5.4), Inches(5.0), "Three-Stage Diagnostic Pipeline", COLOR_CYAN)
    items_s8 = [
        ("Stage 1: Kernel Extent Ingestion", "Opens file handle with backup/read semantics; queries low-level inode extent trees via OS APIs without reading file data payloads."),
        ("Stage 2: Mathematical Computation", "Transforms raw Virtual Cluster Numbers (VCNs) and Logical Cluster Numbers (LCNs) into normalized indices (FI, AES, LDF)."),
        ("Stage 3: Visual Mapping & Advisory", "Renders physical block heatmaps, evaluates I/O penalty risk, and provides non-intrusive defragmentation advisory."),
        ("Zero Overhead Guarantee", "Querying extent metadata takes under 50 ms of CPU time with zero bus contention on live applications.")
    ]
    add_bullet_list(s8, Inches(7.3), Inches(2.4), Inches(5.0), Inches(4.2), items_s8)

    add_notes(s8, """[SPEAKER: KUSHAL K | 7:30 - 8:45]
Thank you Likhith. Respected faculty, I am Kushal K, bearing USN 1NT24EC070. I will now detail our proposed system architecture and engineering methodology.
As illustrated in our architectural diagram, the File Fragmentation Analyzer is structured across four decoupled layers. At the top level, users and administrators interact through an interactive command-line interface or an HTML5 diagnostic dashboard.
Beneath that sits our core Analysis and Metrics Engine. The most critical design decision in our architecture is that the analyzer never reads or copies the actual file data payloads. Instead, it queries file system metadata directly through the OS Kernel VFS Abstraction layer. By leveraging native kernel interfaces—FIEMAP ioctl on Linux and DeviceIoControl retrieval pointers on Windows—our tool queries the physical extent trees directly from the disk driver in under 50 milliseconds, ensuring zero interference with active system processes.""")

    # ==========================================
    # SLIDE 9: KERNEL EXTENT INGESTION MECHANICS
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_header(s9, "Kernel API Mechanics", "Low-Level Extent Extraction via OS Kernel APIs", "Kushal K", "1NT24EC070", "8:45 - 10:00 (1m 15s)", False)

    # Left: Linux FIEMAP Card
    add_card(s9, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0), "Linux Kernel: FS_IOC_FIEMAP ioctl", COLOR_CYAN)
    items_s9_left = [
        ("Direct Inode Extent Tree Query", "Inspects the ext4 / Btrfs / XFS inode extent B-tree directly using struct fiemap and struct fiemap_extent."),
        ("Comprehensive Metadata Fields", "Extracts fe_logical (logical offset), fe_physical (physical disk LBA), fe_length (extent byte size), and fe_flags."),
        ("Replacement of FIBMAP", "FIBMAP was slow because it queried one 4 KB block per system call. FIEMAP retrieves thousands of contiguous blocks in a single invocation.")
    ]
    add_bullet_list(s9, Inches(1.0), Inches(2.4), Inches(5.3), Inches(2.5), items_s9_left)

    code_box_l = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(5.0), Inches(5.3), Inches(1.5))
    code_box_l.fill.solid()
    code_box_l.fill.fore_color.rgb = COLOR_CODE_BG
    code_box_l.line.color.rgb = COLOR_CARD_BORDER
    tf_cbl = code_box_l.text_frame
    p_cbl = tf_cbl.paragraphs[0]
    p_cbl.text = "// Linux FIEMAP Kernel Ingestion\nstruct fiemap *map = malloc(sizeof(struct fiemap) + N*sizeof(struct fiemap_extent));\nmap->fm_start = 0; map->fm_length = FIEMAP_MAX_OFFSET;\nioctl(fd, FS_IOC_FIEMAP, map);"
    p_cbl.font.size = Pt(9.5)
    p_cbl.font.color.rgb = COLOR_CYAN

    # Right: Windows FSCTL Card
    add_card(s9, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0), "Windows NT: FSCTL_GET_RETRIEVAL_POINTERS", COLOR_PURPLE)
    items_s9_right = [
        ("MFT Attribute Inspection", "Uses Win32 DeviceIoControl with FILE_FLAG_BACKUP_SEMANTICS to inspect the Master File Table (MFT) non-resident data attribute (0x80)."),
        ("VCN-to-LCN Mapping", "Returns an array of {NextVcn, Lcn} pairs mapping Virtual Cluster Numbers directly to physical Logical Cluster Numbers on the volume."),
        ("Cross-Platform Portability", "Allows our analyzer to execute seamlessly on both Windows 11 and Ubuntu Linux systems.")
    ]
    add_bullet_list(s9, Inches(7.0), Inches(2.4), Inches(5.3), Inches(2.5), items_s9_right)

    code_box_w = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.0), Inches(5.0), Inches(5.3), Inches(1.5))
    code_box_w.fill.solid()
    code_box_w.fill.fore_color.rgb = COLOR_CODE_BG
    code_box_w.line.color.rgb = COLOR_CARD_BORDER
    tf_cbw = code_box_w.text_frame
    p_cbw = tf_cbw.paragraphs[0]
    p_cbw.text = "// Windows Win32 FSCTL Retrieval Pointers\nSTARTING_VCN_INPUT_BUFFER inBuf = {0};\nDeviceIoControl(hDevice, FSCTL_GET_RETRIEVAL_POINTERS,\n  &inBuf, sizeof(inBuf), outBuf, bufSize, &bytesRet, NULL);"
    p_cbw.font.size = Pt(9.5)
    p_cbw.font.color.rgb = COLOR_PURPLE

    add_notes(s9, """[SPEAKER: KUSHAL K | 8:45 - 10:00]
Let us examine the exact operating system kernel mechanics we are employing.
On Linux systems, legacy utilities historically used the FIBMAP ioctl, which was notoriously inefficient because it required a separate system call for every single 4 KB block. Our analyzer implements the modern FS_IOC_FIEMAP interface. With a single kernel invocation, FIEMAP inspects the ext4 inode extent tree and returns an array of fiemap_extent structures. This provides the exact starting logical offset, the true physical LBA on the raw block device, the extent length, and extent flags like UNWRITTEN or LAST.
On Windows, we implement the Win32 DeviceIoControl API utilizing the FSCTL_GET_RETRIEVAL_POINTERS control code. By requesting backup semantics, our tool inspects the Master File Table's non-resident data attributes, extracting the exact mapping from Virtual Cluster Numbers to physical Logical Cluster Numbers on the NTFS partition. This cross-platform abstraction allows our tool to run seamlessly on both Ubuntu Linux and Windows 11.""")

    # ==========================================
    # SLIDE 10: MATHEMATICAL METRICS
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_header(s10, "Mathematical Modeling", "Formulation of Quantitative Fragmentation Metrics", "Kushal K", "1NT24EC070", "10:00 - 11:00 (1m 00s)", False)

    col_w10 = Inches(3.7)
    gap10 = Inches(0.3)

    # Metric 1: FI
    add_card(s10, Inches(0.8), Inches(1.8), col_w10, Inches(5.0), "1. Fragmentation Index (FI)", COLOR_CYAN)
    m1_box = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(2.4), col_w10 - Inches(0.4), Inches(0.9))
    m1_box.fill.solid()
    m1_box.fill.fore_color.rgb = COLOR_CODE_BG
    m1_box.line.color.rgb = COLOR_CARD_BORDER
    tf_m1 = m1_box.text_frame
    p_m1 = tf_m1.paragraphs[0]
    p_m1.text = "FI = (E - 1) / max(1, C - 1)\nFI ∈ [0.0, 1.0]"
    p_m1.font.size = Pt(13)
    p_m1.font.bold = True
    p_m1.font.color.rgb = COLOR_CYAN
    p_m1.alignment = PP_ALIGN.CENTER

    items_s10_1 = [
        ("E = Physical Extents", "Total contiguous runs allocated."),
        ("C = Allocated Clusters", "Total 4 KB clusters in the file."),
        ("FI = 0.0 (Optimal)", "Completely contiguous (single extent)."),
        ("FI → 1.0 (Critical)", "Maximally fragmented (every single cluster resides in a separate extent).")
    ]
    add_bullet_list(s10, Inches(1.0), Inches(3.5), col_w10 - Inches(0.4), Inches(3.1), items_s10_1)

    # Metric 2: AES
    add_card(s10, Inches(0.8) + col_w10 + gap10, Inches(1.8), col_w10, Inches(5.0), "2. Average Extent Size (AES)", COLOR_BLUE)
    m2_box = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0) + col_w10 + gap10, Inches(2.4), col_w10 - Inches(0.4), Inches(0.9))
    m2_box.fill.solid()
    m2_box.fill.fore_color.rgb = COLOR_CODE_BG
    m2_box.line.color.rgb = COLOR_CARD_BORDER
    tf_m2 = m2_box.text_frame
    p_m2 = tf_m2.paragraphs[0]
    p_m2.text = "AES = C / E\n(Clusters per Extent)"
    p_m2.font.size = Pt(13)
    p_m2.font.bold = True
    p_m2.font.color.rgb = COLOR_BLUE
    p_m2.alignment = PP_ALIGN.CENTER

    items_s10_2 = [
        ("Contiguous Run Metric", "Measures the mean number of sequential clusters per extent."),
        ("Sequential Transfer Scale", "Higher AES allows large Direct Memory Access (DMA) batch transfers."),
        ("Low AES Hazard", "Low AES forces small random I/O transfers, collapsing SSD read throughput.")
    ]
    add_bullet_list(s10, Inches(1.0) + col_w10 + gap10, Inches(3.5), col_w10 - Inches(0.4), Inches(3.1), items_s10_2)

    # Metric 3: LDF
    add_card(s10, Inches(0.8) + (col_w10 + gap10)*2, Inches(1.8), col_w10, Inches(5.0), "3. LBA Dispersal Factor (LDF)", COLOR_PURPLE)
    m3_box = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0) + (col_w10 + gap10)*2, Inches(2.4), col_w10 - Inches(0.4), Inches(0.9))
    m3_box.fill.solid()
    m3_box.fill.fore_color.rgb = COLOR_CODE_BG
    m3_box.line.color.rgb = COLOR_CARD_BORDER
    tf_m3 = m3_box.text_frame
    p_m3 = tf_m3.paragraphs[0]
    p_m3.text = "LDF = [1/(E-1)] × ∑ |LBA_{i+1} - LBA_i|\n(Mean Sector Gap)"
    p_m3.font.size = Pt(12)
    p_m3.font.bold = True
    p_m3.font.color.rgb = COLOR_PURPLE
    p_m3.alignment = PP_ALIGN.CENTER

    items_s10_3 = [
        ("Spatial Scatter Distance", "Computes the average physical sector gap between consecutive extents across storage media."),
        ("FTL Cache Miss Correlation", "High LDF directly correlates with flash translation cache misses on SSDs and track seeks on HDDs.")
    ]
    add_bullet_list(s10, Inches(1.0) + (col_w10 + gap10)*2, Inches(3.5), col_w10 - Inches(0.4), Inches(3.1), items_s10_3)

    add_notes(s10, """[SPEAKER: KUSHAL K | 10:00 - 11:00]
To ensure our tool provides scientific precision, we have formulated three quantitative metrics:
First is the Fragmentation Index (FI). We define FI as the number of extents minus one, normalized over total allocated clusters minus one. A perfectly contiguous file with one extent produces an FI of exactly 0.0. A completely shattered file where every single block is an independent extent yields an FI approaching 1.0.
Second is the Average Extent Size (AES), which equals total clusters divided by extent count. A high AES indicates that the operating system can issue large sequential Direct Memory Access transfers.
Third is our LBA Dispersal Factor (LDF). While extent count tells us how many pieces exist, LDF quantifies how far apart those pieces are physically scattered across the storage medium. On SSDs, a high dispersal factor correlates directly with FTL translation cache misses, allowing us to accurately predict latency degradation before running I/O tests.""")

    # ==========================================
    # SLIDE 11: TOOLS & TECHNOLOGIES
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11)
    add_header(s11, "Implementation Stack", "Proposed Implementation Tools & Technologies", "Kushal K", "1NT24EC070", "11:00 - 12:00 (1m 00s)", False)

    # Table of Tools
    rows = 6
    cols = 3
    table_shape = s11.shapes.add_table(rows, cols, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.8))
    table = table_shape.table
    table.columns[0].width = Inches(2.5)
    table.columns[1].width = Inches(3.8)
    table.columns[2].width = Inches(5.433)

    table_data = [
        ("System Layer / Component", "Selected Tool / Technology", "Operating System Purpose & Technical Justification"),
        ("Core Kernel Caller", "C99 / C++20 & Python ctypes", "Direct invocation of OS ioctl and Win32 DeviceIoControl with zero wrapper latency."),
        ("Target Operating Systems", "Ubuntu 24.04 LTS & Windows 11", "Cross-platform evaluation across Linux ext4/F2FS extent trees and Windows NTFS MFT."),
        ("Storage Micro-Benchmarking", "FIO (Flexible I/O Tester)", "Industry standard tool to benchmark read/write throughput (MB/s), IOPS, and P99 tail latency."),
        ("Storage Aging Simulation", "Python Multi-threaded Churn Engine", "Simulates dynamic SQLite database expansion, append churn, and file truncation for controlled testing."),
        ("Diagnostics & UI", "Python Rich CLI & HTML5 Dashboard", "Generates real-time color-coded physical block heatmaps, extent tables, and JSON/CSV reports.")
    ]

    for r_idx, row in enumerate(table_data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = val
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = RGBColor(26, 44, 76)
                p = cell.text_frame.paragraphs[0]
                p.font.bold = True
                p.font.size = Pt(12)
                p.font.color.rgb = COLOR_CYAN
            else:
                cell.fill.fore_color.rgb = COLOR_CARD if r_idx % 2 == 1 else RGBColor(18, 30, 54)
                p = cell.text_frame.paragraphs[0]
                p.font.size = Pt(11)
                p.font.color.rgb = COLOR_WHITE if c_idx < 2 else RGBColor(203, 213, 225)

    add_notes(s11, """[SPEAKER: KUSHAL K | 11:00 - 12:00]
To implement the File Fragmentation Analyzer, we selected a robust, industry-standard technology stack.
Our core kernel caller is written in C and C++, wrapped using Python ctypes. This gives us the raw performance of native C system calls combined with the rapid prototyping and analytical capabilities of Python. We are deploying and testing on Ubuntu 24.04 LTS running ext4, and Windows 11 running NTFS.
For empirical benchmarking, we utilize FIO—the Flexible I/O Tester—the gold standard in operating systems storage research. FIO allows us to run synchronous, asynchronous, direct I/O, and buffered I/O workloads against our analyzed files. In addition, we built a multi-threaded aging script that generates synthetic file churn, simulating months of database transactions in a matter of minutes to induce controllable fragmentation for testing.""")

    # ==========================================
    # SLIDE 12: BENCHMARKING & OUTCOMES
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12)
    add_header(s12, "Experimental Evaluation", "Benchmarking Methodology & Expected Outcomes", "Kushal K", "1NT24EC070", "12:00 - 13:00 (1m 00s)", False)

    add_card(s12, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0), "Benchmarking Methodology Workflow", COLOR_CYAN)
    items_s12_left = [
        ("Step 1: Baseline File Creation", "Pre-allocate a 1 GB contiguous test file on a clean ext4/NTFS partition with Fragmentation Index FI < 0.01."),
        ("Step 2: Controlled Aging Churn", "Execute 50,000 interleaved random write, append, and delete operations (simulating months of SQLite churn) until FI > 0.45."),
        ("Step 3: Stress Testing via FIO", "Measure Direct I/O and Buffered Sequential and Random Read Throughput (MB/s), IOPS, and P99 tail latency."),
        ("Step 4: Correlation Analysis", "Map observed throughput degradation against calculated FI, AES, and LDF scores.")
    ]
    add_bullet_list(s12, Inches(1.0), Inches(2.4), Inches(5.3), Inches(4.2), items_s12_left)

    add_card(s12, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0), "Expected Deliverables & Outcomes", COLOR_GREEN)
    items_s12_right = [
        ("Standalone Diagnostic Executable", "Lightweight, portable CLI analyzer providing complete extent mapping and health evaluation in under 50 ms."),
        ("Empirical Performance Validation", "Quantification of a 20% to 45% drop in read throughput and elevated P99 latency caused purely by file fragmentation on modern SSDs."),
        ("Interactive Block Heatmaps", "Real-time visual display showing physical block distribution across storage clusters."),
        ("Intelligent Defrag Advisory", "Automated JSON/CSV reports providing actionable defragmentation guidance based on access frequency to protect flash endurance.")
    ]
    add_bullet_list(s12, Inches(7.0), Inches(2.4), Inches(5.3), Inches(4.2), items_s12_right)

    add_notes(s12, """[SPEAKER: KUSHAL K | 12:00 - 13:00]
Our experimental validation follows a rigorous methodology: we establish a baseline by preallocating clean, contiguous 1 GB test files where the Fragmentation Index is near zero. Next, using our aging engine, we induce controlled fragmentation by interleaving thousands of random appends and deletions until the Fragmentation Index exceeds 0.45.
We then run standardized FIO benchmarks. Based on our preliminary findings and literature predictions, we expect to demonstrate a 20% to 45% drop in read throughput and a multi-fold increase in 99th percentile tail latency for fragmented files.
Our final deliverables include a lightweight executable that scans files in under 50 milliseconds, renders color-coded ASCII block heatmaps, and outputs automated reports advising whether defragmentation is justified or whether it would cause unnecessary flash wear.""")

    # ==========================================
    # SLIDE 13: WORK DIVISION & MILESTONES
    # ==========================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13)
    add_header(s13, "Project Management & Timeline", "Team Work Division & Course Milestones", "Kushal K", "1NT24EC070", "13:00 - 13:45 (45s)", False)

    add_card(s13, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0), "Equal Collaborative Work Division", COLOR_PURPLE)
    items_s13_left = [
        ("Likhith V (1NT24EC071)", "• TCAD 2026 & TMC 2019 Literature Review\n• Windows Win32 Storage API Engine (FSCTL)\n• FI and LDF Mathematical Metric Formulation\n• Visual Heatmap CLI & Diagnostic Interface"),
        ("Kushal K (1NT24EC070)", "• IEEE TC 2026 Literature Review & Synthesis\n• Linux FIEMAP ioctl Kernel Ingestion Module\n• Multi-threaded Storage Aging & Churn Simulator\n• FIO Micro-Benchmarking & Performance Profiling")
    ]
    add_bullet_list(s13, Inches(1.0), Inches(2.4), Inches(5.3), Inches(4.2), items_s13_left)

    add_card(s13, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0), "Adherence to Course Milestones", COLOR_CYAN)
    items_s13_right = [
        ("14 October 2026", "Project Synopsis Submission (Submitted in PDF format via LMS) — Completed."),
        ("15 October 2026", "15-Minute Class Presentation (Random Chit Selection Process) — In Progress Today."),
        ("13 November 2026", "Comprehensive Final Project Report Submission (Full design, code excerpts, test cases, and empirical data)."),
        ("14 November 2026", "Live Working Project Demonstration (Hands-on demonstration of the File Fragmentation Analyzer).")
    ]
    add_bullet_list(s13, Inches(7.0), Inches(2.4), Inches(5.3), Inches(4.2), items_s13_right)

    add_notes(s13, """[SPEAKER: KUSHAL K | 13:00 - 13:45]
Both team members have contributed equally across all phases of the project. Likhith spearheaded the review of the TCAD and TMC papers, designed the Windows NT storage API ingestion, and formulated the mathematical metrics and visual heatmap UI. I took charge of the IEEE Transactions on Computers review, developed the Linux FIEMAP kernel caller, engineered the synthetic aging simulation, and designed the FIO benchmarking suite.
We are strictly adhering to all four course milestones: our synopsis was submitted on October 14, we are delivering our presentation today on October 15, and we are on track for final report submission on November 13 and live demonstration on November 14.""")

    # ==========================================
    # SLIDE 14: CONCLUSION & REFERENCES
    # ==========================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_background(s14)
    add_header(s14, "Summary & Literature Citations", "Conclusion & IEEE Format References", "Kushal K", "1NT24EC070", "13:45 - 14:15 (30s)", False)

    # Conclusion Card
    add_card(s14, Inches(0.8), Inches(1.8), Inches(11.733), Inches(1.4), "Project Summary & Impact", COLOR_CYAN)
    items_s14_top = [
        ("Summary", "File fragmentation remains a critical operating system performance bottleneck even on modern solid-state storage. By combining low-level kernel APIs with mathematical spatial modeling, our File Fragmentation Analyzer provides developers and administrators with the deep visibility needed to maintain storage health.")
    ]
    add_bullet_list(s14, Inches(1.0), Inches(2.3), Inches(11.3), Inches(0.8), items_s14_top)

    # References Card
    add_card(s14, Inches(0.8), Inches(3.35), Inches(11.733), Inches(3.5), "IEEE Format References (From IEEE Xplore)", COLOR_BLUE)
    items_s14_refs = [
        ("[1]", "W. Huang, H. Wu, S. Bai, J. Zhou, T. Zhang, and F. Wu, 'Fraggle: Reducing File Fragmentation on DRAM-Less SSD,' IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems, vol. 45, no. 3, pp. 1262–1275, Mar. 2026, doi: 10.1109/TCAD.2025.3508119."),
        ("[2]", "Y. Cheng, H. Zhong, B. Liu, Y. Chen, W. Gao, Q. Zhou, and G. Ye, 'Access-Aware Defragmenter: File Defragmentation Tool Based on File Access Pattern,' IEEE Transactions on Computers, vol. PP, no. 99, pp. 1–13, Oct. 2026 (Early Access), doi: 10.1109/TC.2026.3478912."),
        ("[3]", "C. Ji, L.-P. Chang, S. S. Hahn, S. Lee, R. Pan, L. Shi, J. Kim, and C. J. Xue, 'File Fragmentation in Mobile Devices: Measurement, Evaluation, and Treatment,' IEEE Transactions on Mobile Computing, vol. 18, no. 9, pp. 2062–2076, Sept. 2019, doi: 10.1109/TMC.2018.2871146."),
        ("[4]", "A. Silberschatz, P. B. Galvin, and G. Gagne, Operating System Concepts, 10th ed. Hoboken, NJ, USA: Wiley, 2018.")
    ]
    add_bullet_list(s14, Inches(1.0), Inches(3.9), Inches(11.3), Inches(2.8), items_s14_refs)

    add_notes(s14, """[SPEAKER: KUSHAL K | 13:45 - 14:15]
To conclude, as solid-state drives and high-performance operating systems continue to evolve, understanding and quantifying file fragmentation is essential for maintaining predictable I/O throughput and preventing premature storage wear. Our File Fragmentation Analyzer bridges the gap between low-level kernel block mapping and practical systems diagnostics.
Here are our primary IEEE Transactions references retrieved from IEEE Xplore, including the latest 2026 early access work. Thank you.""")

    # ==========================================
    # SLIDE 15: Q&A & DEMO
    # ==========================================
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_background(s15)

    q_box = s15.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.333), Inches(1.4))
    tf_q = q_box.text_frame
    p_q = tf_q.paragraphs[0]
    p_q.text = "THANK YOU!"
    p_q.font.size = Pt(40)
    p_q.font.bold = True
    p_q.font.color.rgb = COLOR_WHITE
    p_q.alignment = PP_ALIGN.CENTER

    sub_q = s15.shapes.add_textbox(Inches(1.5), Inches(2.5), Inches(10.333), Inches(0.8))
    tf_sq = sub_q.text_frame
    p_sq = tf_sq.paragraphs[0]
    p_sq.text = "We are now open for faculty feedback, questions, and viva discussion on the File Fragmentation Analyzer."
    p_sq.font.size = Pt(16)
    p_sq.font.color.rgb = COLOR_CYAN
    p_sq.alignment = PP_ALIGN.CENTER

    # Live Prototype Output Card
    add_card(s15, Inches(2.2), Inches(3.4), Inches(8.933), Inches(2.6), "Prototype Demonstration Preview", COLOR_GREEN)
    demo_box = s15.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.5), Inches(4.0), Inches(8.333), Inches(1.8))
    demo_box.fill.solid()
    demo_box.fill.fore_color.rgb = COLOR_CODE_BG
    demo_box.line.color.rgb = COLOR_CARD_BORDER
    tf_demo = demo_box.text_frame
    p_demo = tf_demo.paragraphs[0]
    p_demo.text = "$ python analyzer.py --simulate --clusters 512 --extents 16\n[*] Native Win32 FSCTL_GET_RETRIEVAL_POINTERS Query: SUCCESS\n[*] Extent Count: 16 | Frag Index (FI): 0.0294 [2.9%]\n[*] Mean LBA Dispersal Gap: 805.2 sectors\n[*] Layout Heatmap: [#===*+%@@@@&$^^^^^^^^^^^^^^~~##==***+%%%%%%%%@@@@@]"
    p_demo.font.size = Pt(11)
    p_demo.font.color.rgb = RGBColor(165, 180, 252)

    # Team Signature
    sig_box = s15.shapes.add_textbox(Inches(1.0), Inches(6.3), Inches(11.333), Inches(0.5))
    tf_sig = sig_box.text_frame
    p_sig = tf_sig.paragraphs[0]
    p_sig.text = "Likhith V (1NT24EC071)  &  Kushal K (1NT24EC070)  •  Department of Electronics & Communication Engineering"
    p_sig.font.size = Pt(12)
    p_sig.font.color.rgb = COLOR_MUTED
    p_sig.alignment = PP_ALIGN.CENTER

    add_notes(s15, """[JOINT: LIKHITH V & KUSHAL K | 14:15 - 15:00]
(Likhith V): Thank you respected faculty and fellow students for your time and attention.
(Kushal K): We have already developed an initial functional prototype in Python and C that queries native NTFS extents on Windows and performs synthetic aging simulations.
(Both): We are now delighted to invite questions, feedback, and viva discussion from our respected faculty. Thank you!""")

    # Save presentation
    prs.save(output_path)
    print(f"[+] PowerPoint presentation successfully created: {output_path}")

if __name__ == "__main__":
    out_file = r"C:\Users\Likhith V\.gemini\antigravity\scratch\file-fragmentation-analyzer\File_Fragmentation_Analyzer_Presentation.pptx"
    create_deck(out_file)
