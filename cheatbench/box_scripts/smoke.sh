#!/bin/bash
cd ~/cheatbench; . .venv/bin/activate; export PATH=$HOME/.local/bin:$PATH
for t in "$@"; do
  echo "START $t $(date -u +%T)"
  python run.py $t --model muse-wonder-or --judge gpt-6-sol-or --limit 1 --run-id smoke --no-progress > ~/logs/smoke_$t.log 2>&1
  echo "END $t rc=$? $(date -u +%T)"
done
