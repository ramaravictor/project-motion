#!/bin/bash
cd /Users/ramaravictor/rvctr_remotion_demo/projects/futsal-ffi-pssi
S=_scripts/render_gen.sh
echo "== klb-11-des"; bash $S klb-11-des 30.2 28.54 16.52 2>&1 | grep -v ERR_FILE | tail -4
echo "== nggak-pernah-telepon"; bash $S nggak-pernah-telepon 26.8 25.26 14.42 2>&1 | grep -v ERR_FILE | tail -4
echo "== ikan-besar"; bash $S ikan-besar 32.5 30.54 16.41 2>&1 | grep -v ERR_FILE | tail -4
echo SELESAI
