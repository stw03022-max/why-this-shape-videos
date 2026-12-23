#!/bin/bash
# 정해진 구간만 굽는다: ./run.sh 시작 끝 [결과이름]    끊겨도 다시 실행하면 이어서 굽는다
set -e; cd "$(dirname "$0")"; W=/tmp/render_work; mkdir -p $W/F
if [ ! -x $W/v/bin/python ]; then PY=$(command -v python3.13 || true); if [ -z "$PY" ]; then pip install -q uv; uv venv -q --python 3.13 $W/v; uv pip install -q --python $W/v/bin/python bpy==5.3.1 numpy==2.5.5 pillow==13.0.0 scipy==1.18.1; else $PY -m venv $W/v; $W/v/bin/pip install -q bpy==5.3.1 numpy==2.5.5 pillow==13.0.0 scipy==1.18.1; fi; fi
command -v ffmpeg >/dev/null || (apt-get update -qq; apt-get install -y -qq ffmpeg)
$W/v/bin/python -W ignore ep3_film.py $W/F --frames $1:$2 > $W/log_$1.txt 2>&1
$W/v/bin/python - "$1" "$2" "$W/F" <<'P'
import sys,os;sys.path.insert(0,".");import ep3_film as E;a,b,d=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
m=[f for f in range(a,min(b,E.NF)) if E.at(f)[0]!="물속" and not os.path.exists(f"{d}/{f:05d}.png")];print("빠진 장:",m);sys.exit(1 if m else 0)
P
mkdir -p ../parts; ls $W/F | awk -v a=$1 -v b=$2 '{n=substr($0,1,5)+0; if(n>=a&&n<b)print}' > $W/list_$1.txt
# 그림을 차례대로 이어 거의 원본 화질로 묶는다(물속 구간은 따로 만들어 비어 있다)
sed "s|^|$W/F/|" $W/list_$1.txt | xargs cat | ffmpeg -v error -y -f image2pipe -framerate 24 -c:v png -i - -c:v libx264 -crf 8 -preset slow -pix_fmt yuv444p ../parts/part_$(printf %05d $1)_$(printf %05d $2).mp4
echo "완료 $(wc -l < $W/list_$1.txt)장"; ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 ../parts/part_$(printf %05d $1)_$(printf %05d $2).mp4; ls -la ../parts
