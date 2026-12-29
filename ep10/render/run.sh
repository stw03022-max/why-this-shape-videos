rm -rf fr; mkdir fr
for k in 0 1 2 3; do OMP_NUM_THREADS=1 ../v/bin/python -c "
import cv2;cv2.setNumThreads(1)
import shot12 as s
s.load();s.bgs()
for n in range($k,int(s.END*24),4): cv2.imwrite(f'fr/{n:04d}.jpg',s.frame(n),[1,93])
" & done; wait; ls fr | wc -l; du -sh fr
