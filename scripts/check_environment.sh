#!/usr/bin/env bash

set -euo pipefail

echo "========================================"
echo " YOCTO BUILD ENVIRONMENT VERIFICATION"
echo "========================================"

echo
echo "===== Operating System ====="
cat /etc/os-release

echo
echo "===== CPU Information ====="
nproc

echo
echo "===== Memory Information ====="
free -h

echo
echo "===== Disk Space ====="
df -h /

echo
echo "===== Python Version ====="
python3 --version

echo
echo "===== Git Version ====="
git --version

echo
echo "========================================"
echo " Environment verification completed"
echo "========================================"
