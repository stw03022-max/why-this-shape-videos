cd /tmp/claude-0/s/884718978746/scratchpad/lj; xargs -P 4 -L 1 sh -c 'TH=1 ../v/bin/python doll.py $0 $1 $2 $3 $4 2>&1 | grep -E "Error|Traceback"; true' < chunks.txt; ls d/*_*.png | wc -l
