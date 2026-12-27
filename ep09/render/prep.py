import cv2,numpy as np,json
for n in("stand","fly","sit","truck"):
    m=cv2.imread(f"g/{n}.png",-1).astype("f4");a=m[...,3:]/255;cv2.imwrite(f"g/{n}_in.png",m[...,:3]*a+np.array([190,186,182.])*(1-a))
man="1930s skier man wearing vintage leather roller skates with four wheels, red knitted wool sweater, cream knit hat with pompom, round ski goggles, brown wool knickers trousers, long cream socks, holding bamboo ski poles, side view, full body, plain light grey studio background, realistic, sharp, detailed fabric, film photography"
J=[dict(n="st50",i="g/stand_in.png",f=.5,p="photo of a "+man+", crouching with bent knees, waiting, serious face",s=3),
dict(n="fl50",i="g/fly_in.png",f=.5,p="photo of a "+man+", falling backwards into the air, legs kicked up, arms thrown up, surprised face",s=3),
dict(n="si50",i="g/sit_in.png",f=.5,p="photo of a "+man+", sitting upright, legs hanging down, serious calm face",s=3),
dict(n="tr50",i="g/truck_in.png",f=.5,p="photo of a 1930s dark green pickup truck with a tall wooden beam frame built on the truck bed, side view, worn paint, dusty tires, sunlight, plain light grey background, realistic, sharp, film photography",s=3),
dict(n="bgA",w=1344,h=768,k=6,p="photo of an empty 1930s american railroad yard street in midsummer, flat side view, red brick warehouse wall and wooden freight buildings in the distance, dry grass, dusty concrete road in the foreground, blazing sun, clear pale blue sky, no people, no cars, film photography, realistic, detailed",s=11),
dict(n="bgB",w=1344,h=768,k=6,p="wide photo of a flat dusty street beside a 1930s railroad yard in Omaha Nebraska in hot summer, old brick warehouses far away, parked freight boxcars far away, green trees, bright sunlight, blue sky, empty road, no people, realistic film photography",s=5)]
json.dump(J[:3],open("j1.json","w"));json.dump(J[3:],open("j2.json","w"))
