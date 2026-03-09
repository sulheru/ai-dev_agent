#!/usr/bin/env bash

OUTFILE="machine_info_$(date +%Y%m%d_%H%M%S).txt"

echo "=====================================" | tee $OUTFILE
echo "AI-DEVELOPER MACHINE INFO REPORT" | tee -a $OUTFILE
echo "Generated: $(date)" | tee -a $OUTFILE
echo "=====================================" | tee -a $OUTFILE
echo "" | tee -a $OUTFILE

section () {
echo "" | tee -a $OUTFILE
echo "-------------------------------------" | tee -a $OUTFILE
echo "$1" | tee -a $OUTFILE
echo "-------------------------------------" | tee -a $OUTFILE
}

section "HOSTNAME"
hostname | tee -a $OUTFILE

section "OS INFORMATION"
uname -a | tee -a $OUTFILE
echo "" | tee -a $OUTFILE
cat /etc/os-release 2>/dev/null | tee -a $OUTFILE

section "CPU"
lscpu 2>/dev/null | tee -a $OUTFILE

section "MEMORY"
free -h | tee -a $OUTFILE

section "DISK"
df -h | tee -a $OUTFILE

section "PYTHON"
which python 2>/dev/null | tee -a $OUTFILE
which python3 2>/dev/null | tee -a $OUTFILE
python3 --version 2>/dev/null | tee -a $OUTFILE

section "PIP"
which pip 2>/dev/null | tee -a $OUTFILE
which pip3 2>/dev/null | tee -a $OUTFILE
pip3 --version 2>/dev/null | tee -a $OUTFILE

section "VIRTUALENV"
python3 -m venv --help >/dev/null 2>&1 && echo "venv available" | tee -a $OUTFILE

section "SQLITE"
which sqlite3 2>/dev/null | tee -a $OUTFILE
sqlite3 --version 2>/dev/null | tee -a $OUTFILE

section "GIT"
which git 2>/dev/null | tee -a $OUTFILE
git --version 2>/dev/null | tee -a $OUTFILE

section "DOCKER"
which docker 2>/dev/null | tee -a $OUTFILE
docker --version 2>/dev/null | tee -a $OUTFILE

section "CURRENT USER"
whoami | tee -a $OUTFILE
id | tee -a $OUTFILE

section "CURRENT DIRECTORY"
pwd | tee -a $OUTFILE

section "DIRECTORY CONTENT"
ls -lah | tee -a $OUTFILE

echo "" | tee -a $OUTFILE
echo "=====================================" | tee -a $OUTFILE
echo "END OF REPORT" | tee -a $OUTFILE
echo "Saved to: $OUTFILE"
echo "=====================================" | tee -a $OUTFILE

