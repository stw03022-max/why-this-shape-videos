#!/bin/bash
# 정해진 장면만 굽는다: ./run.sh "이름 이름 ..."   끊겨도 다시 실행하면 이어서 굽는다
set -e; cd "$(dirname "$0")"; W=${W:-/tmp/render_work8}; mkdir -p $W ../parts
P="bpy==5.3.1 numpy==2.5.5 scipy"
if ! $W/v/bin/python -c "import bpy,scipy" 2>/dev/null; then PY=$(command -v python3.13 || true); if [ -z "$PY" ]; then pip install -q uv; uv venv -q --allow-existing --python 3.13 $W/v; uv pip install -q --python $W/v/bin/python $P; else $PY -m venv $W/v; $W/v/bin/pip install -q $P; fi; fi
command -v ffmpeg >/dev/null || (apt-get update -qq; apt-get install -y -qq ffmpeg)
for K in $1; do
  D=$W/$K; ST=0
  case $K in
    F2) N=63; SH=1 $W/v/bin/python -W ignore shatter.py $D 0-$N 12 75;;
    F4) N=89; SH=4 $W/v/bin/python -W ignore shatter.py $D 0-$N 12 75;;
    F8a) N=33; SH=8 $W/v/bin/python -W ignore shatter.py $D 0-$N 12 75;;
    F10) N=120; SH=2 $W/v/bin/python -W ignore shatter.py $D 0-$N 12 75;;
    F5) N=139; $W/v/bin/python -W ignore seat.py x $D 0-$N 14 75;;
    F5u) N=33; ST=139; $W/v/bin/python -W ignore seat.py x $D 139-172 14 75;;
    R7u) N=8; ST=157; $W/v/bin/python -W ignore mech.py 6 $D 157-165 10 75;;
    R6a) N=30; SWAP=1 TS=1.85 $W/v/bin/python -W ignore mech.py 6 $D 0-30 10 75;;
    R6b) N=30; ST=30; SWAP=1 TS=1.85 $W/v/bin/python -W ignore mech.py 6 $D 30-60 10 75;;
    R6c) N=28; ST=60; SWAP=1 TS=1.85 $W/v/bin/python -W ignore mech.py 6 $D 60-88 10 75;;
    F6b) N=29; $W/v/bin/python -W ignore farm3.py x $D 0-$N 14 75;;
    F6c) N=32; DROP=1 $W/v/bin/python -W ignore mech.py 6 $D 0-$N 10 75;;
    R3) N=114; $W/v/bin/python -W ignore mech.py 2 $D 0-$N 10 75;;
    R7) N=157; $W/v/bin/python -W ignore mech.py 6 $D 0-$N 10 75;;
    R9) N=110; $W/v/bin/python -W ignore mech.py 8 $D 0-$N 10 75;;
    F8b) N=118; $W/v/bin/python -W ignore stand.py 8 $D 0-$N 14 75;;
    F9a) N=58; $W/v/bin/python -W ignore stand.py 9 $D 0-$N 14 75;;
  esac > $W/log_$K.txt 2>&1
  C=$(ls $D/*.png | wc -l); [ "$C" = "$N" ] || { echo "$K 빠짐: $C/$N"; exit 1; }
  O=../parts/$K; ffmpeg -v error -y -framerate 24 -start_number $ST -i $D/%04d.png -frames:v $N -filter_complex "[0]format=rgba,split[a][b];[b]alphaextract,format=gray[m];[a]premultiply=inplace=1,format=rgb24[c]" -map "[c]" -c:v libx264 -crf 9 -preset slow -pix_fmt yuv444p ${O}_c.mp4 -map "[m]" -c:v libx264 -crf 9 -preset slow -pix_fmt yuv420p ${O}_m.mp4
  if ls $D/*.json >/dev/null 2>&1; then $W/v/bin/python -c "import json,glob,sys;json.dump([json.load(open(f)) for f in sorted(glob.glob(sys.argv[1]+'/*.json'))],open(sys.argv[2],'w'))" $D ${O}.json; fi
  echo "$K 완료 $N장, 묶인 장 수 $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 ${O}_c.mp4)"
done; echo 모두완료
