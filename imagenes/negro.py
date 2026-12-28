import numpy as np
from PIL import Image
for a,b in(('polocafe','polomono'),('chcafe','chmono')):
    x=np.array(Image.open(f'src/prendas/{a}.webp')).astype(float);L=x[...,:3]@[.3,.59,.11];m=x[...,3]>200
    med=np.median(L[m]);n=31+(L-med)*.85;n=np.where(L>med+70,L*.9,n)   # conserva cierre y etiqueta
    n=np.clip(n,8,235);o=np.dstack([n,n,np.clip(n*1.04,0,255),x[...,3]]).astype(np.uint8)
    Image.fromarray(o,'RGBA').save(f'src/prendas/{b}.webp',quality=84,method=6)
