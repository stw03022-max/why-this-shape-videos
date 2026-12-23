#!/bin/bash
# 정해진 구간만 굽는다: ./run.sh 시작 끝    끊겨도 다시 실행하면 이어서 굽는다
set -e; cd "$(dirname "$0")"; W=${W:-/tmp/render_work2}; mkdir -p $W/F; export FLOW="$(cd ../flow && pwd)"
P="bpy==5.3.1 numpy==2.5.5 pillow==13.0.0 scipy==1.18.1 scikit-image"
if ! $W/v/bin/python -c "import bpy,skimage,scipy,PIL" 2>/dev/null; then PY=$(command -v python3.13 || true); if [ -z "$PY" ]; then pip install -q uv; uv venv -q --allow-existing --python 3.13 $W/v; uv pip install -q --python $W/v/bin/python $P; else $PY -m venv $W/v; $W/v/bin/pip install -q $P; fi; fi
command -v ffmpeg >/dev/null || (apt-get update -qq; apt-get install -y -qq ffmpeg)
[ -f /usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf ] || (apt-get update -qq; apt-get install -y -qq fonts-nanum fonts-nanum-extra)
$W/v/bin/python -W ignore ep4_film.py $W/F --frames $1:$2 --size 648x1152 --spp 8 > $W/log_$1.txt 2>&1
$W/v/bin/python - "$1" "$2" "$W/F" <<'Q'
import sys,os;a,b,d=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
m=[f for f in range(a,b) if not os.path.exists(f"{d}/{f:05d}.png")];print("빠진 장:",m);sys.exit(1 if m else 0)
Q
mkdir -p ../parts; O=../parts/part_$(printf %05d $1)_$(printf %05d $2).mp4
for ((i=$1;i<$2;i++)); do cat $W/F/$(printf %05d $i).png; done | ffmpeg -v error -y -f image2pipe -framerate 24 -c:v png -i - -c:v libx264 -crf 8 -preset slow -pix_fmt yuv444p $O
echo "완료 $(($2-$1))장, 묶인 장 수: $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $O)"
