#!/bin/bash
# 정해진 구간만 굽는다: ./run.sh 장면(a~e) 시작 끝    끊겨도 다시 실행하면 이어서 굽는다
set -e; cd "$(dirname "$0")"; W=${W:-/tmp/render_work7}; mkdir -p $W/F
P="bpy==5.3.1 numpy==2.5.5"
if ! $W/v/bin/python -c "import bpy" 2>/dev/null; then PY=$(command -v python3.13 || true); if [ -z "$PY" ]; then pip install -q uv; uv venv -q --allow-existing --python 3.13 $W/v; uv pip install -q --python $W/v/bin/python $P; else $PY -m venv $W/v; $W/v/bin/pip install -q $P; fi; fi
command -v ffmpeg >/dev/null || (apt-get update -qq; apt-get install -y -qq ffmpeg)
$W/v/bin/python -W ignore p3d.py $W/F $1 $2-$3 12 75 > $W/log_$2.txt 2>&1
$W/v/bin/python - "$2" "$3" "$W/F" <<'Q'
import sys,os,json;a,b,d=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
m=[f for f in range(a,b) if not os.path.exists(f"{d}/{f:04d}.png")];print("빠진 장:",m)
if m: sys.exit(1)
os.makedirs("../parts",exist_ok=True);json.dump({f:json.load(open(f"{d}/{f:04d}.json")) for f in range(a,b)},open(f"../parts/{a:04d}_{b:04d}.json","w"))
Q
O=../parts/$(printf %04d $2)_$(printf %04d $3)
ffmpeg -v error -y -framerate 24 -start_number $2 -i $W/F/%04d.png -frames:v $(($3-$2)) -filter_complex "[0]format=rgba,split[a][b];[b]alphaextract,format=gray[m];[a]premultiply=inplace=1,format=rgb24[c]" -map "[c]" -c:v libx264 -crf 9 -preset slow -pix_fmt yuv444p ${O}_c.mp4 -map "[m]" -c:v libx264 -crf 9 -preset slow -pix_fmt yuv420p ${O}_m.mp4
echo "완료 $(($3-$2))장, 묶인 장 수: $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 ${O}_c.mp4)"
