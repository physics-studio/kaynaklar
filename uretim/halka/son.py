import json,subprocess,os
from PIL import Image
exec(open('kapanis.py').read())
n=json.load(open("n.json"))
son=Image.open(f"frames/{n-1:05d}.jpg").convert("RGB"); bgc=frame(0)
k=n
for i in range(9): Image.blend(son,bgc,(i+1)/9).save(f"frames/{k:05d}.jpg",quality=92); k+=1
for i in range(int(SURE*30)): frame(i/30).save(f"frames/{k:05d}.jpg",quality=92); k+=1
json.dump({"kapanis":n,"toplam":k},open("son.json","w")); print(k/30,"s")
