# Endereza cada gorra a una misma vista de frente. Lo que tapa la mano o corta la foto se completa con el otro lado
import cv2,sys,numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator,splprep,splev
D=sys.argv[1] if len(sys.argv)>1 else 'fotos';W,H,M=640,520,20
P=lambda l:np.float32(l)
# T TL TR UL UR ML MR SL SR SC
CO=P([(300,18),(178,42),(422,42),(96,118),(504,118),(62,215),(538,215),(56,305),(544,305),(300,318)])+M
# SL SC SR sL sR BL BR BC qL qR
VI=P([(56,305),(300,318),(544,305),(40,372),(560,372),(48,452),(552,452),(300,425),(160,440),(440,440)])+M
G=dict(
 backpack=('b1d0e86d',[(512,364),(335,380),(680,402),(196,458),(800,508),(112,640),(862,650),(86,846),(880,924),(485,878)],
  [(84,850),(485,884),(885,932),(20,1000),(908,1080),(0,1180),(905,1238),(420,1108),(230,1125),(680,1160)],410,1.12,1.0,[]),
 thirtyone=('0a431865',[(410,280),(230,288),(630,318),(70,390),(765,400),(8,650),(885,650),(4,1000),(908,975),(450,1080)],
  [(4,1015),(450,1086),(908,982),(4,1180),(920,1150),(30,1560),(920,1515),(420,1585),(200,1590),(660,1562)],400,1.15,1.1,[]),
 nystrass=('af1c5c26',[(530,437),(370,455),(690,450),(240,520),(835,530),(162,690),(890,690),(138,945),(908,942),(530,948)],
  [(136,952),(530,952),(908,950),(126,1080),(920,1080),(150,1298),(920,1255),(540,1208),(340,1250),(750,1215)],0,1.2,1.25,[]),
 gotica=('7ab1692b',[(405,524),(230,540),(590,535),(92,590),(790,600),(22,760),(856,800),(10,1080),(888,1022),(440,1072)],
  [(8,1088),(440,1082),(890,1030),(4,1250),(920,1200),(8,1470),(920,1432),(480,1432),(230,1455),(700,1432)],0,1.2,1.25,[]),
 estrella=('b6a96616',[(440,185),(260,205),(630,225),(110,320),(800,380),(22,560),(884,600),(4,835),(900,862),(440,765)],
  [(4,850),(440,772),(902,872),(4,900),(918,1000),(4,1015),(912,1150),(420,908),(180,930),(650,965)],0,1.15,1.15,
  [(0,0),(924,0),(924,620),(884,540),(850,490),(806,486),(750,462),(702,445),(697,380),(645,312),(590,280),(540,290),(500,285),(455,262),(430,250),(405,258),(365,256),(200,290),(0,420)]),
 nynegra=('7757fba3',[(330,440),(100,438),(560,462),(-170,540),(850,560),(-240,800),(885,800),(-75,1100),(735,1100),(330,1158)],
  [(-75,1108),(330,1166),(735,1108),(-135,1250),(800,1250),(-65,1640),(725,1640),(395,1690),(140,1700),(570,1700)],330,1.0,.95,[(0,0),(4,0),(4,1480),(170,1490),(200,1590),(400,1590),(400,1900),(0,1900)]))
g=np.stack(np.meshgrid(np.arange(W),np.arange(H)),-1).astype(np.float32)
def curva(pts,s=0):
    t,_=splprep(np.array(pts).T,s=s,k=3);return np.array(splev(np.linspace(0,1,200),t)).T
def mascara(poly):
    m=np.zeros((H*4,W*4),np.uint8);cv2.fillPoly(m,[np.int32(poly*4)],255);return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
C=dict(zip('T TL TR UL UR ML MR SL SR SC'.split(),CO));V=dict(zip('SL SC SR sL sR BL BR BC qL qR'.split(),VI))
cop=curva([C[k] for k in('SL','ML','UL','TL','T','TR','UR','MR','SR')]);cos=curva([C['SR'],(C['SR']+C['SC'])/2+(0,4),C['SC'],(C['SL']+C['SC'])/2+(0,4),C['SL']])
mc=mascara(np.r_[cop,cos])
lado=lambda a,b,c:curva([V[a],V[b],V[c],V[c]+((V['BC']-V[c])*.05+(0,6))])
mv=mascara(np.r_[lado('SL','sL','BL'),curva([V['BL']+(12,6),V['qL'],V['BC'],V['qR'],V['BR']+(-12,6)]),lado('SR','sR','BR')[::-1],cos])
def warp(im,val,d,s):
    q=RBFInterpolator(d.astype(float),np.array(s,float),kernel='thin_plate_spline',smoothing=.3)(g.reshape(-1,2)).reshape(H,W,2).astype(np.float32)*im.shape[1]/924
    return cv2.remap(im,q[...,0],q[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.remap(val,q[...,0],q[...,1],cv2.INTER_LINEAR,borderValue=0)
def completa(c,v,m,e=15,b=5):
    v=(v>.98).astype(np.uint8);v=cv2.erode(v,np.ones((5,5)));a=cv2.GaussianBlur(cv2.erode(v,np.ones((e,e))).astype(np.float32),(0,0),b)*v
    ec,ev=c[:,::-1],v[:,::-1];falta=(v==0)&(ev==0)&(m>.02)
    base=np.median(c[(v>0)&(m>.9)],0);otro=np.where((ev>0)[...,None],ec,base);k=a[...,None];o=c*k+otro*(1-k)
    if falta.any():
        f=cv2.GaussianBlur(falta.astype(np.float32),(0,0),6)[...,None];o=o*(1-f)+cv2.GaussianBlur(o,(0,0),25)*f
    return o
for n,(f,co,vi,corte,gan,gam,fuera) in G.items():
    im=np.array(Image.open(f'{D}/{f}-image.jpg').convert('RGB')).astype(np.float32);im=cv2.GaussianBlur(im,(0,0),.7);s=im.shape[1]/924
    val=np.ones(im.shape[:2],np.float32)
    if n=='estrella': # detras hay una bolsa: se pinta de tela negra
        q=np.zeros(val.shape,np.uint8);cv2.fillPoly(q,[np.int32(P(fuera)*s)],255);q=cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),3)[...,None]
        im=im*(1-q)+(np.float32([21,21,23])+np.random.default_rng(2).normal(0,2,im.shape[:2]+(1,)))*q
    elif fuera:cv2.fillPoly(val,[np.int32(P(fuera)*s)],0)
    cc,v1=warp(im,val,CO,co);val2=val.copy();val2[:,:int(corte*s)]=0;cv,v2=warp(im,val2,VI,vi)
    cc=completa(cc,v1,mc,*((61,16) if n=='nynegra' else ()));cv=completa(cv,v2,mv)
    k=mc[...,None];o=cc*k+cv*(1-k);A=np.clip(mc+mv,0,1)
    o=255*np.clip(o/255*gan,0,1)**(1/gam)
    if n!='backpack':o[...,2]=np.minimum(o[...,2],np.maximum(o[...,0],o[...,1])*1.02+2);o[...,1]=np.minimum(o[...,1],o[...,0]*1.03+2)
    # sombra suave en los lados para dar volumen
    x=np.abs(g[...,0]-W/2)/(W/2);o*=(1-.28*np.clip((x-.62)/.38,0,1)**1.5)[...,None]
    I=Image.fromarray(np.dstack([np.clip(o,0,255),A*255]).astype(np.uint8),'RGBA');b=I.getchannel('A').getbbox();I=I.crop(b);I.thumbnail((520,480),Image.LANCZOS)
    I.save(f'src/prendas/{n}.webp',quality=84,method=6,alpha_quality=90);print(n,I.size)
