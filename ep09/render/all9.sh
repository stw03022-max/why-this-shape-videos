cd /tmp/claude-0/s/884718978746/scratchpad/sk; mkdir -p seg; rm -f seg/*; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
i=0; for r in "0 360" "360 720" "720 1080" "1080 1424"; do nice ../v/bin/python -W ignore seg9.py $r seg/$i.mp4 & i=$((i+1)); done; wait
for i in 0 1 2 3; do echo "file '$i.mp4'"; done > seg/l.txt; ffmpeg -y -v error -f concat -safe 0 -i seg/l.txt -c copy raw.mp4 && ../v/bin/python -W ignore fin9.py sound full.wav | tail -2 && ../v/bin/python -W ignore fin9.py film raw.mp4 full.wav full.mp4; ls -la full.mp4
