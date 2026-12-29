import cv2,numpy as np,json
for n in "ha hb ra rb slp fly bust pump".split():
    m=cv2.imread(f"g/{n}.png",-1).astype("f4");a=m[...,3:]/255;bg=np.array([120,104,92.]) if n in("slp","fly","bust") else np.array([190,186,182.]);r=np.random.default_rng(3);h,w=a.shape[:2];z=r.normal(0,1,(h,w,1))*7+cv2.resize(r.normal(0,1,(h//5,w//5)),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]*4;cv2.imwrite(f"g/{n}_in.png",(m[...,:3]*a+bg*(1-a)+z*(a*.9+.1)).clip(0,255))
end=", side view, full body, plain light grey studio background, realistic, sharp, detailed fabric, natural skin texture, wrinkled cloth folds, raw photo, 1940s film photography, 35mm grain"
A="photo of a 1940s young british man, short brown hair, navy blue wool sweater, dark grey trousers, black leather shoes"
B="photo of a 1940s old british man, grey hair, grey moustache, brown knitted cardigan, dark trousers, brown leather shoes"
D="photo of a 1940s doctor man, brown hair, white long lab coat, dark trousers, black leather shoes, eyes closed, fast asleep, peaceful face"
de=", side view, full body, plain dark blue grey studio background, realistic, sharp, detailed fabric, natural skin texture, wrinkled cloth folds, raw photo, 1940s film photography, 35mm grain"
J1=[dict(n="slp",i="g/slp_in.png",f=.62,p=D+", limp relaxed body"+de,s=3),dict(n="fly",i="g/fly_in.png",f=.62,p=D+", limp relaxed body, arms hanging loosely backwards"+de,s=3),
dict(n="bust",i="g/bust_in.png",f=.62,p="photo of a 1940s doctor man, brown hair, white lab coat, eyes closed, fast asleep, peaceful healthy rosy face, black rubber breathing tube held in his mouth, side profile view, upper body, plain dark blue grey studio background, realistic, sharp, natural skin texture, wrinkled cloth folds, raw photo, 1940s film photography, 35mm grain",s=3),
dict(n="pump",i="g/pump_in.png",f=.62,p=A+", crouching, squeezing a black rubber breathing bag with both hands, bored serious face"+end,s=3)]
J2=[dict(n="ha",i="g/ha_in.png",f=.62,p=A+", leaning forward, both arms reaching down to lift something, very serious face"+end,s=3),dict(n="hb",i="g/hb_in.png",f=.62,p=B+", leaning forward, both arms reaching down to lift something, very serious face"+end,s=3),
dict(n="ra",i="g/ra_in.png",f=.62,p=A+", both arms stretched forward, hands open, very serious face"+end,s=3),dict(n="rb",i="g/rb_in.png",f=.62,p=B+", both arms stretched forward, hands open, very serious face"+end,s=3)]
J3=[dict(n="pool",w=832,h=1216,k=6,p="photo of an empty 1940s indoor swimming pool seen from the water, flat front view, calm turquoise water filling the lower half, white tiled pool edge and tiled deck, white and green tiled wall with tall arched windows, soft daylight, no people, film photography, realistic, detailed",s=11),
dict(n="under",w=832,h=1216,k=6,p="underwater photo inside an empty old swimming pool, looking up toward the bright rippling water surface, light rays, turquoise clear water, white tiled wall and tiled floor, no people, realistic, detailed",s=5)]
for i,j in enumerate((J1,J2,J3),1): json.dump(j,open(f"j{i}.json","w"))
