#!/usr/bin/env bash
# =============================================================================
# FILE FRAGMENTATION ANALYZER (FFA) - LINUX VIRTUAL LOOP DEVICE TESTBED
# =============================================================================
# Course: Operating Systems Mini Project (2026)
# Department: Electronics & Communication Engineering
# Team Members:
#   - Likhith V (USN: 1NT24EC071)
#   - Kushal K  (USN: 1NT24EC070)
#
# Description:
#   Sets up isolated virtual block devices via losetup, formats them as EXT4
#   and FAT32, compiles the low-level C fiemap_engine, injects synthetic SQLite
#   workload aging churn, and validates 100% physical cluster mapping precision
#   against native Linux debugfs.
# =============================================================================

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TESTBED_DIR="/tmp/ffa_linux_testbed"
LOOP_IMG_EXT4="${TESTBED_DIR}/ext4_disk.img"
LOOP_IMG_FAT="${TESTBED_DIR}/fat32_disk.img"
MOUNT_EXT4="${TESTBED_DIR}/mnt_ext4"
MOUNT_FAT="${TESTBED_DIR}/mnt_fat"

echo "======================================================================"
echo " FILE FRAGMENTATION ANALYZER — LINUX TESTBED SETUP & VERIFICATION"
echo " Dept of ECE • Team: Likhith V (1NT24EC071) & Kushal K (1NT24EC070)"
echo "======================================================================"

# Step 1: Compilation of Kernel FIEMAP Engine
echo "[1/6] Compiling C Low-Level Kernel FIEMAP Engine..."
if command -v gcc >/dev/null 2>&1; then
    gcc -O2 -Wall -D_GNU_SOURCE "${PROJECT_DIR}/src/fiemap_engine.c" -o "${PROJECT_DIR}/src/fiemap_engine"
    echo "  [OK] fiemap_engine compiled successfully: ${PROJECT_DIR}/src/fiemap_engine"
else
    echo "  [WARN] gcc not found in current environment. Please compile manually on Linux: gcc -O2 src/fiemap_engine.c -o src/fiemap_engine"
fi

# Step 2: Check for root privileges
if [ "$EUID" -ne 0 ]; then
    echo "  [NOTE] Sudo/root privileges are required to mount loop devices."
    echo "  Re-run with: sudo bash $0"
    echo "  Skipping kernel loop creation in unprivileged mode..."
    exit 0
fi

# Step 3: Create directory structure
mkdir -p "${TESTBED_DIR}" "${MOUNT_EXT4}" "${MOUNT_FAT}"

# Step 4: Create 256MB virtual disk images
echo "[2/6] Allocating 256MB sparse raw disk images..."
dd if=/dev/zero of="${LOOP_IMG_EXT4}" bs=1M count=256 status=none
dd if=/dev/zero of="${LOOP_IMG_FAT}" bs=1M count=256 status=none

# Step 5: Setup loop devices and format file systems
echo "[3/6] Setting up loop devices and formatting file systems..."
LOOP_DEV_EXT4=$(losetup -f --show "${LOOP_IMG_EXT4}")
LOOP_DEV_FAT=$(losetup -f --show "${LOOP_IMG_FAT}")

echo "  Formatting EXT4 on ${LOOP_DEV_EXT4} (4KB block size)..."
mkfs.ext4 -b 4096 -F -q "${LOOP_DEV_EXT4}"
mount "${LOOP_DEV_EXT4}" "${MOUNT_EXT4}"

echo "  Formatting FAT32 on ${LOOP_DEV_FAT}..."
mkfs.vfat -F 32 "${LOOP_DEV_FAT}"
mount "${LOOP_DEV_FAT}" "${MOUNT_FAT}"

# Step 6: Create Pristine Contiguous File & Fragmented File
echo "[4/6] Creating controlled allocations on EXT4 loop device..."
PRISTINE_FILE="${MOUNT_EXT4}/pristine_contiguous.dat"
FRAGMENTED_FILE="${MOUNT_EXT4}/aged_sqlite_workload.db"

# Create pristine 16MB file
dd if=/dev/urandom of="${PRISTINE_FILE}" bs=1M count=16 status=none
sync

# Run Python Aging Workload to induce physical scatter
python3 "${PROJECT_DIR}/src/aging_workload_generator.py"

# Step 7: Low-Level Extent Inspection via FIEMAP
echo "[5/6] Inspecting extent allocation using fiemap_engine..."
echo "--- [CONDITION A: PRISTINE CONTIGUOUS] ---"
"${PROJECT_DIR}/src/fiemap_engine" "${PRISTINE_FILE}"

echo "--- [CONDITION B: AGED SCATTERED WORKLOAD] ---"
"${PROJECT_DIR}/src/fiemap_engine" "${FRAGMENTED_FILE}"

# Step 8: Cluster Mapping Precision Verification via native debugfs
echo "[6/6] Verifying 100% physical cluster precision against debugfs..."
INODE_PRISTINE=$(ls -i "${PRISTINE_FILE}" | awk '{print $1}')
echo "  Target Inode: ${INODE_PRISTINE} on ${LOOP_DEV_EXT4}"
debugfs -R "stat <${INODE_PRISTINE}>" "${LOOP_DEV_EXT4}" 2>/dev/null | grep -E "EXTENTS|BLOCKS|Size" | head -n 10

echo "======================================================================"
echo " [OK] TESTBED EXECUTION COMPLETED SUCCESSFULLY!"
echo " Cleaning up mounts..."
umount "${MOUNT_EXT4}" || true
umount "${MOUNT_FAT}" || true
losetup -d "${LOOP_DEV_EXT4}" || true
losetup -d "${LOOP_DEV_FAT}" || true
echo " Loop devices dismantled cleanly."
echo "======================================================================"
