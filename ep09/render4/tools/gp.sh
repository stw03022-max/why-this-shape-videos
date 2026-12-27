#!/bin/bash
# 끝난 조각 모으기: 가지마다 ep09/parts 의 mp4 를 $S/sk/n4/pt 로
S=/tmp/claude-0/s/884718978746/scratchpad; mkdir -p $S/sk/n4/pt; cd /home/user/why-this-shape-videos
for i in 1 2 3 4 5 6 7; do for r in 11 12; do git fetch -q origin claude/render$r-$i 2>/dev/null || continue; for f in $(git ls-tree --name-only FETCH_HEAD ep09/parts/ 2>/dev/null | grep mp4); do git show FETCH_HEAD:$f > $S/sk/n4/pt/$(basename $f); done; done; done; cp ep09/parts/*.mp4 $S/sk/n4/pt/ 2>/dev/null
for f in $S/sk/n4/pt/*.mp4; do echo "$(basename $f) $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width -of csv=p=0 $f)"; done
