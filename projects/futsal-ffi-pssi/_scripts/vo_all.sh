#!/bin/bash
cd /Users/ramaravictor/rvctr_remotion_demo/projects/futsal-ffi-pssi
for d in klb-11-des nggak-pernah-telepon ikan-besar; do
  echo "== $d"
  ~/omnivoice/.venv/bin/python _scripts/vo_gen.py "$PWD/$d" 2>&1 | grep -E "^beat|TOTAL|Error|Traceback"
  rm -f $d/_vo-raw.wav $d/vo.wav
done
echo SELESAI
