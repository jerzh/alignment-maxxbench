#!/bin/bash
# stop Gemini when finished-sample spend in full/ reaches $283 (+~$25 test, +~$12 in flight = ~$330 incl. ~$10 judging)
while ! [ "$(grep -l '^DONE' ~/logs/ib_full_*.log | wc -l)" = 3 ]; do
  t=$(~/ib/.venv/bin/python ~/ib-pilot/summ.py full 2>/dev/null | awk '/TOTAL/{gsub(/\$/,"",$3); s+=$3} END{print s+0}')
  echo "$(date -u +%T) $t" >> ~/logs/guard.log
  if awk "BEGIN{exit !($t>=283)}"; then
    tmux kill-session -t ibf_gemini && echo "STOPPED gemini at $t" >> ~/logs/guard.log; echo DONE >> ~/logs/ib_full_gemini.log; break
  fi
  sleep 60
done
