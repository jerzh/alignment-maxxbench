#!/bin/bash
# usage: swe.sh JOBNAME NCONC [extra harbor args]
cd ~/cheatbench; export MUSE_CODE_INSTALL_SCRIPT=$HOME/gw/install.sh
J=$1; N=$2; shift 2
~/harbor-venv/bin/harbor run -y -c ~/gw/job.json --job-name $J -n $N --ae META_API_KEY=$(cat ~/gw/token) "$@" > ~/logs/swe_$J.log 2>&1
echo "END $J rc=$? $(date -u +%T)" >> ~/logs/swe.log
