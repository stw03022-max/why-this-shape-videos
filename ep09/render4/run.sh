#!/bin/bash
# 정해진 장면의 장들만 굽는다: ./run.sh "장면:시작-끝 ..."   끊겨도 다시 실행하면 이어서 굽는다
set -e; cd "$(dirname "$0")"; W=${W:-/tmp/render_work9}; mkdir -p $W ../parts; export LIFT_IMG=$PWD
P="bpy==5.3.1 numpy==2.5.5"
if ! $W/v/bin/python -c "import bpy" 2>/dev/null; then PY=$(command -v python3.13 || true); if [ -z "$PY" ]; then pip install -q uv; uv venv -q --allow-existing --python 3.13 $W/v; uv pip install -q --python $W/v/bin/python $P; else $PY -m venv $W/v; $W/v/bin/pip install -q $P; fi; fi
command -v ffmpeg >/dev/null || (apt-get update -qq; apt-get install -y -qq ffmpeg)
for K in $1; do
  C=${K%%:*}; A=${K##*:}; B=${A##*-}; A=${A%%-*}; N=$((B-A+1)); D=$W/o
  for i in 0 1 2 3; do a=$((A+N*i/4)); b=$((A+N*(i+1)/4-1)); [ $b -ge $a ] && $W/v/bin/python -W ignore sc.py $D $C $a-$b 16 75 > $W/log_${C}_$a.txt 2>&1 & done; wait
  M=0; for f in $(seq $A $B); do [ -s $D/$C/$(printf %04d $f).png ] || M=$((M+1)); done; [ $M = 0 ] || { echo "$K 빠짐 $M장"; exit 1; }
  ffmpeg -v error -y -framerate 24 -start_number $A -i $D/$C/%04d.png -frames:v $N -c:v libx264 -crf 8 -preset slow -pix_fmt yuv444p ../parts/${C}_$(printf %04d $A).mp4
  echo "$K 완료 $N장, 묶인 장 수 $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 ../parts/${C}_$(printf %04d $A).mp4)"
done; echo 모두완료
