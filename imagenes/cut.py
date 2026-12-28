import cv2,numpy as np
from scipy import ndimage as nd
im=cv2.imread('fotos/inventario.jpg')
print(im[5,5],im[700,60],im[1440,2500])
g=im.min(2).astype(int)
m=nd.binary_dilation(g<246,iterations=3)
m=nd.binary_fill_holes(m)
l,n=nd.label(m)
for i,s in enumerate(nd.find_objects(l)):
    a=(l[s]==i+1).sum()
    if a>4000: print(i+1,s[1].start,s[0].start,s[1].stop,s[0].stop,a)
