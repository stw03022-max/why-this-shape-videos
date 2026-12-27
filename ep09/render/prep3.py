import cv2,numpy as np,json
for n in("siski","stskim","siskim","wab","wbb"):
    m=cv2.imread(f"g/{n}.png",-1).astype("f4");a=m[...,3:]/255;cv2.imwrite(f"g/{n}_in.png",(m[...,:3]*a+np.array([190,186,182.])*(1-a)).astype("u1"))
E_=", side view, full body, plain light grey studio background, realistic, sharp film photography";old="photo of a 1930s skier man, red knitted wool sweater, cream knit hat with pompom, brown wool knickers, cream socks, leather boots on long wooden skis"
mod="photo of a modern skier man, blue ski jacket, white ski helmet, black pants, grey ski boots on skis";wk="photo of a serious 1930s businessman in brown three-piece suit and fedora hat, walking briskly"
J=[dict(n="stski",i="g/stski_in.png",f=.5,p=old+", crouching with bamboo poles, serious face"+E_,s=3),dict(n="siski",i="g/siski_in.png",f=.5,p=old+", sitting upright, blank face looking at the camera"+E_,s=3),
dict(n="tow",i="g/tow_in.png",f=.5,p=old+", holding a thick hemp rope with both hands, leaning back, struggling face"+E_,s=3),
dict(n="stmod",i="g/stskim_in.png",f=.5,p=mod+", crouching with poles, waiting"+E_,s=3),dict(n="simod",i="g/siskim_in.png",f=.5,p=mod+", sitting upright, blank face looking at the camera"+E_,s=3),
dict(n="wa",i="g/wab_in.png",f=.52,p=wk+E_,s=3),dict(n="wb",i="g/wbb_in.png",f=.52,p=wk+", big stride"+E_,s=3),
dict(n="hand",i="g/hand_in.png",f=.55,p="close-up photo of a man's hand and forearm in a red knitted wool sweater sleeve, reaching to the right, fingers pinching, plain light grey background, sharp, realistic",s=3)]
T=[dict(n="mount",w=1536,h=640,k=6,p="wide straight-on photo of a snowy mountain ridge and pine forest, bright clear blue sky, sunny winter day, ski resort slope, no people, no buildings, realistic photography",s=5),
dict(n="snow",w=1024,h=1024,k=6,p="top-down photo of flat groomed snow surface with faint ski tracks, soft texture, even sunlight, no objects",s=4),
dict(n="boss",w=832,h=1216,k=6,p="photo of a chubby 1930s boss in pinstripe suit with mustache laughing out loud with mouth wide open, eyes closed, sitting behind a wooden desk in an old office, pointing finger, film photography",s=8),
dict(n="glove",w=832,h=1216,k=6,p="close-up photo of a ragged leather ski mitten with big torn holes and loose threads, gripping a thick rough hemp rope, blurred snow slope background, sharp, realistic film photography",s=6),
dict(n="desk",w=832,h=1216,k=6,p="top-down photo of an old dark wooden office desk, empty surface, wood grain, warm lamp light, 1930s, no objects",s=3),
dict(n="stack",w=832,h=1216,k=6,p="photo of a tall messy stack of old paper documents and folders on a wooden desk, straight front view, 1930s office, dark wall background, warm light, realistic film photography",s=7)]
json.dump(J,open("j5.json","w"));json.dump(T,open("j6.json","w"))
