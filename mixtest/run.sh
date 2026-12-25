#!/bin/bash
# 시험 장면 굽기: ./run.sh 장면 시작 끝 가지이름   끊겨도 다시 실행하면 이어서 굽는다
set -e; cd "$(dirname "$0")"; W=/tmp/render_mix; mkdir -p $W
V=$(ls -d /tmp/render_work*/v 2>/dev/null | head -1 || true); V=${V:-$W/v}
P="bpy==5.3.1 numpy==2.5.5 pillow==13.0.0 scipy==1.18.1 scikit-image"
if ! $V/bin/python -c "import bpy,skimage,scipy,PIL" 2>/dev/null; then pip install -q uv; uv venv -q --allow-existing --python 3.13 $V; uv pip install -q --python $V/bin/python $P; fi
$V/bin/python -W ignore mix3d.py $W/F 720x1280 8 $1 $2 $3 > $W/log.txt 2>&1
mkdir -p out; N=0; for f in $W/F/0*.png; do cp $f out/; N=$((N+1)); done; echo "완료 $N장"
