"""난리 → 떠오름 이어 주기: 겹칠 자리에 떠오름을 10장 먼저 굽는다. python ep4_bridge.py 폴더 시작 끝 [난리|떠오름]"""
import sys;import ep4_film as E;import ep4_scenes as Z
o,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);n=sys.argv[4] if len(sys.argv)>4 else "난리";s,e=(E.A(1,.75),E.E_(2)) if n=="난리" else (E.E_(2),E.A(2,3.95))
for f in range(a,b): E.draw(Z,f"{o}/{f:05d}.png",n,(f/E.FPS-s)/(e-s),(f-E.CUT[2])/E.FPS,648,1152,8)
