#!/bin/bash
# Render ulang frame Blender bab 1–6 (dengan latar baru), lalu render HTML + VO + gabung.
# Pakai (dari root repo): caffeinate -i bash projects/blender-coba/render-ulang-latar.sh
set -u
cd "$(dirname "$0")/../.."
bash projects/blender-coba/render-blender.sh || exit 1
bash projects/blender-coba/render-semua.sh
