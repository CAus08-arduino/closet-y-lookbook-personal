import cv2,numpy as np
from scipy.interpolate import RBFInterpolator
from scipy import ndimage as nd
from PIL import Image
U='fotos/'
def foto(f): return np.array(Image.open(U+f+'-image.jpg').convert('RGB')).astype(np.float32)
def cut(n): return np.array(Image.open(f'src/prendas/{n}.webp')).astype(np.float32)
def warp(src,s,d,W,H,pad=0):
    # d -> s, mapeo suave por puntos de control
    f=RBFInterpolator(np.array(d,float),np.array(s,float),kernel='thin_plate_spline',smoothing=.5)
    gx,gy=np.meshgrid(np.linspace(0,W-1,W//6),np.linspace(0,H-1,H//6));q=f(np.c_[gx.ravel(),gy.ravel()]).astype(np.float32)
    mx=cv2.resize(q[:,0].reshape(gx.shape),(W,H),interpolation=cv2.INTER_CUBIC);my=cv2.resize(q[:,1].reshape(gx.shape),(W,H),interpolation=cv2.INTER_CUBIC)
    return cv2.remap(src,mx,my,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def guarda(n,rgb,a):
    o=np.dstack([np.clip(rgb,0,255),np.clip(a,0,255)]).astype(np.uint8);ys,xs=np.where(o[...,3]>12)
    I=Image.fromarray(o[ys.min():ys.max()+1,xs.min():xs.max()+1],'RGBA');I.thumbnail((560,640),Image.LANCZOS);I.save(f'src/prendas/{n}.webp',quality=84,method=6,alpha_quality=90)
# Playera lisa a partir de la blanca: 2x
b=cut('axblanca');rgb=b[...,:3].astype(np.uint8);H,W=rgb.shape[:2]
g=rgb.mean(2);m=np.zeros((H,W),np.uint8);z=slice(140,262),slice(140,420)
m[z]=(cv2.morphologyEx(g.astype(np.float32),cv2.MORPH_CLOSE,np.ones((31,31)))[z]-g[z]>5);m[36:78,240:320]=1
m=cv2.dilate(m,np.ones((5,5)));lis=cv2.inpaint(rgb,m,5,cv2.INPAINT_TELEA)
lis=cv2.resize(lis,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).astype(np.float32);A=cv2.resize(b[...,3],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
SH=lis.mean(2)/245;SH=np.clip(SH,0,1.04)[...,None];H,W=SH.shape[:2]
rng=np.random.default_rng(4);gr=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.1)[...,None]
def pega(base,pr,al,x,y):
    h,w=pr.shape[:2];s=SH[y:y+h,x:x+w]
    base[y:y+h,x:x+w]=base[y:y+h,x:x+w]*(1-al)+pr*np.clip(s,.6,1.02)*al
# 1. Lacoste verde
v=np.array([50,98,70],np.float32)*(SH**2.1)+gr*2.4
f=foto('6b0352e4');mn=f.min(2);loc=cv2.GaussianBlur(mn,(0,0),1)
X,Y=np.meshgrid(np.arange(f.shape[1]),np.arange(f.shape[0]))
sat=(f[...,1]-f[...,0])/np.maximum(f[...,1],1)
bl=np.clip((.30-cv2.GaussianBlur(sat,(0,0),1.2))/.16,0,1)*(loc>70)
fold=700-(Y-865)*(48/535)
izq=bl*(X<fold-3)*(X>225)*(Y>850)*(Y<1400);der=bl*(X>fold+1)*(X<1000)*(Y>1170)*(Y<1440)
der=der*(1-((X<fold+22)&(Y<1192)))
g=185;K=3;C=np.zeros((620,1000),np.float32) # lienzo: x-230, y-830
C=np.maximum(C,izq[830:1450,230:1230] if f.shape[1]>=1230 else np.pad(izq[830:1450,230:],((0,0),(0,1230-f.shape[1]))))
D=np.zeros_like(C);dd=der[830:1450,230:];D[:,g:g+dd.shape[1]]=dd[:,:1000-g] if dd.shape[1]>1000-g else dd;C=np.maximum(C,D)
def poly(p,val=1,):
    t=np.zeros((620*4,1000*4),np.uint8);cv2.fillPoly(t,[(np.array([[x-230,y-830] for x,y in p])*4).astype(np.int32)],255);t=cv2.GaussianBlur(cv2.resize(t,(1000,620),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),1.3)
    global C;C=np.maximum(C,t) if val else np.minimum(C,1-t)
poly([(668,872),(700,866),(722,852),(738,854),(752,838),(770,840),(786,822),(806,816),(790,850),(762,888),(728,925),(690,952),(672,960)]) # punta de la cola
poly([(655,1108),(694,1112),(690,1158),(655,1152)]);poly([(640,1186),(668,1190),(694,1212),(690,1296),(640,1296)]) # S
poly([(704,1113),(772,1124),(770,1168),(752,1166),(750,1300),(716,1300),(718,1160),(702,1158)]) # T
poly([(782,1126),(838,1140),(836,1180),(812,1176),(811,1198),(834,1202),(833,1236),(810,1234),(809,1262),(836,1264),(836,1304),(764,1302),(766,1180),(782,1180)]) # E
poly([(846,1184),(868,1190),(868,1424),(830,1408),(800,1378),(782,1345),(765,1314),(846,1314)]) # cuello
poly([(600,1312),(775,1314),(740,1340),(705,1336),(690,1365),(655,1372),(640,1392),(606,1372)]) # pecho
P=cv2.resize(C,(int(1000*.56),int(620*.56)),interpolation=cv2.INTER_AREA)[...,None]
xs=np.where(P.max((0,2))>.4)[0];x0=(W-(xs.min()+xs.max()))//2
pega(v,np.full(P.shape[:2]+(3,),(240,242,243),np.float32),P,x0,225)
guarda('cocodrilo',v,A)
# 2. Spider-Man
lo=cv2.resize(rng.random((9,9)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)+.35*cv2.resize(rng.random((26,26)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
t=np.clip((lo-.62)/.45,0,1)[...,None]*.8
v=(np.array([222,176,134])*(1-t)+np.array([240,220,208])*t)*(SH**1.5)+gr*2.4
f=foto('d7ef00d2');w,h=470,600
s=[(78,1168),(138,1367),(183,1520),(235,1700),(253,1768),(290,1872),(330,2010),(375,2125),(275,1122),(312,1315),(370,1620),(378,1695),(640,1032),(900,975),(1188,908),(1172,1150),(1122,1400),(1090,1640),(1000,1862),(500,2095),(610,2045),(720,1990),(850,1928)]
d=[(0,0),(0,.206),(0,.37),(0,.55),(0,.617),(0,.72),(0,.86),(0,1),(.17,0),(.17,.206),(.17,.55),(.17,.617),(.5,0),(.74,0),(1,0),(1,.25),(1,.5),(1,.75),(1,1),(.18,1),(.34,1),(.52,1),(.74,1)]
p=warp(cv2.GaussianBlur(f,(0,0),.8),s,[(x*(w-1),y*(h-1)) for x,y in d],w,h)
lum=cv2.GaussianBlur(p.max(2),(0,0),120);p=p*np.clip(lum.mean()/lum,.8,1.3)[...,None];p=np.clip((p-14)*1.42,0,250);p[...,2]*=.95
e=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None]*np.ones((h,1)),np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]);al=np.clip((e-3)/3,0,1)[...,None]*.97
pega(v,p.astype(np.float32),al,(W-w)//2,235);guarda('spidey',v,A)
# 3. Tommy blanca
v=lis.copy()*.995;f=foto('47f6a3d2').mean(2);bg=cv2.GaussianBlur(cv2.morphologyEx(cv2.GaussianBlur(f,(0,0),2),cv2.MORPH_CLOSE,np.ones((91,91))),(0,0),20);r=np.clip(f/bg,0,1.02)
o=np.float32([(295,1270),(1085,950),(355,1430)]);w,h=600,300;M=cv2.getAffineTransform(o,np.float32([(45,165),(555,165),(45,275)]))
k=cv2.warpAffine(cv2.GaussianBlur(r,(0,0),1).astype(np.float32),M,(w,h),flags=cv2.INTER_LINEAR,borderValue=1.)
ink=np.clip((.86-k)/.42,0,1);sh=np.clip(k,.82,1);sh=np.where(ink>0,1,np.clip(.35+.65*sh/.97,.9,1))
e=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None]*np.ones((h,1)),np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]);e=np.clip(e/30,0,1);sh=1-(1-sh)*e;ink=ink*e
cv2.imwrite('tmp/ink.png',ink*255)
x,y=(W-w)//2,170;v[y:y+h,x:x+w]=v[y:y+h,x:x+w]*(sh*(1-ink))[...,None]+np.array([30,36,56])*ink[...,None]
guarda('hilfiger',v,A)
# 4. Pants adidas: endereza cada pierna
f=foto('16466c73');W2,H2=700,1320
piernas=[([(100,390),(60,650),(85,900),(150,1250),(215,1560),(290,1782),(330,385),(560,420),(590,600),(650,800),(690,1000),(700,1200),(708,1400),(695,1580),(640,1700),(440,1755),(100,505),(330,520),(540,498),(240,1230),(515,1230),(390,1075),(380,1325)],
 [(95,6),(38,300),(28,560),(30,820),(36,1060),(42,1272),(215,3),(332,8),(332,250),(332,430),(328,620),(318,800),(306,980),(296,1120),(290,1272),(165,1276),(80,105),(215,108),(332,106),(72,812),(248,812),(168,690),(160,892)]),
 ([(560,420),(590,600),(650,800),(690,1000),(700,1200),(800,1400),(884,1580),(872,1690),(890,1725),(1010,1705),(1165,1615),(1180,1450),(1165,1200),(1100,950),(980,690),(870,500),(790,405),(740,335),(540,498),(790,425)],
 [(332,8),(332,250),(332,430),(334,620),(342,800),(354,980),(362,1120),(366,1215),(370,1272),(500,1276),(618,1272),(626,1060),(634,820),(632,560),(622,300),(592,150),(580,100),(566,6),(332,106),(570,106)])]
out=np.zeros((H2,W2,3),np.float32);AL=np.zeros((H2,W2),np.float32)
con=[[(95,6),(332,8),(332,430),(318,800),(296,1120),(290,1272),(42,1272),(30,820),(28,560),(38,300),(80,105)],[(332,8),(566,6),(580,100),(622,300),(632,560),(634,820),(626,1060),(618,1272),(370,1272),(362,1120),(342,800),(332,430)]]
def suave(p,n=16):
    return p
for (s,d),c in zip(piernas,con):
    d=[(x+20,y+20) for x,y in d];c=[(x+20,y+20) for x,y in c]
    q=warp(cv2.GaussianBlur(f,(0,0),.8),s,d,W2,H2);t=np.zeros((H2,W2),np.uint8);cv2.fillPoly(t,[np.array(c,np.int32)],255);t=t>0;out[t]=q[t];AL[t]=255
AL=cv2.GaussianBlur(AL,(0,0),14);AL=np.clip((AL-118)*8,0,255);AL=cv2.GaussianBlur(AL,(0,0),1.2)
am=np.clip((out[...,0]-out[...,2]-45)/40,0,1)[...,None]
L=out.mean(2);Ls=cv2.GaussianBlur(L,(0,0),45);n=np.clip(30+(cv2.bilateralFilter(L.astype(np.float32),9,18,5)-Ls)*.75+(Ls-60)*.12,6,120)
edge=cv2.GaussianBlur(AL,(0,0),16)/255;n=n*np.clip(.55+.5*edge,0,1)
out=np.dstack([n,n,n*1.06])*(1-am)+np.clip(out*1.03,0,250)*am
inn=cv2.erode((AL>250).astype(np.uint8),np.ones((9,9)));idx=nd.distance_transform_edt(inn==0,return_distances=False,return_indices=True);out=np.where((inn==0)[...,None],out[idx[0],idx[1]]*.85,out)
guarda('smiley',out,AL)
# 5. Carpenter café
f=foto('61353627');T=40;f=np.concatenate([np.repeat(f[:1],T,0),f[:1010]]);hh,ww=f.shape[:2];X,Y=np.meshgrid(np.arange(ww),np.arange(hh)-T)
pol=[(146,-14),(240,3),(330,8),(420,4),(486,-14),(491,40),(501,85),(510,120),(515,150),(522,290),(531,335),(538,345),(538,377),(530,380),(525,440),(514,520),(520,550),(518,600),(512,690),(518,800),(520,880),(510,900),(504,926),(440,938),(377,936),(370,912),(345,870),(348,780),(356,690),(371,615),(350,560),(332,450),(325,375),(320,440),(314,590),(296,630),(311,700),(318,790),(338,870),(337,920),(330,970),(311,985),(262,955),(180,920),(184,810),(168,770),(158,650),(148,560),(142,538),(126,505),(117,420),(114,330),(120,300),(125,240),(128,150),(134,80)]
t=np.zeros((hh*4,ww*4),np.uint8);cv2.fillPoly(t,[((np.array(pol)+[0,T])*4).astype(np.int32)],255);PA=cv2.resize(t,(ww,hh),interpolation=cv2.INTER_AREA).astype(np.float32)
sm=cv2.GaussianBlur(f,(0,0),1.5);br=((sm[...,0]-sm[...,2])/np.maximum(sm[...,0],1)>.52)&(sm[...,0]>sm[...,1]*1.12)
br=nd.binary_closing(br,iterations=5)
costura=45-15*((X-330)/150.)**2;arr=Y<costura+4
# pretina: se repite el tramo visible bajo la cintura
ban=(X<250)|(X>412)|(Y<9)
sx=272+np.abs(((X-272)%104)-52).astype(int);sy=np.clip((Y-costura+45-15*((sx-330)/150.)**2),9,48).astype(int)+T
relleno=f[sy,sx]
usa=arr&ban;f2=np.where(usa[...,None],relleno,f)
arriba=(Y<150)&~arr;mano=((X<140)&(Y>120)&(Y<305)|(X>500)&(Y>125)&(Y<300))&(PA>0);malo=mano|((~br)&(PA>0)&~arr&((X<150)|(X>495)|((X<215)&(Y<60))|((X>365)&(Y>905))|((X>440)&(Y<45))));malo=cv2.dilate(malo.astype(np.uint8),np.ones((7,7)))*(~arr)
f2=cv2.inpaint(np.clip(f2,0,255).astype(np.uint8),(malo*255).astype(np.uint8),7,cv2.INPAINT_TELEA).astype(np.float32)
for y in range(118+T,306+T):
    pass
for y in range(22+T,118+T):
    for x in range(484,540): f2[y,x]=f2[y,968-x]
for y in range(118+T,306+T):
    for x in range(100,144): f2[y,x]=f[y,288-x]
    for x in range(497,560): f2[y,x]=f[y,994-x]

f3=np.clip(f2*1.5,0,250)
bb=cv2.erode(nd.binary_fill_holes(br).astype(np.uint8),np.ones((3,3)));al=PA*np.where((bb>0)|(Y<310)|((X>365)&(Y>890)),1,0)
inn=cv2.erode((al>250).astype(np.uint8),np.ones((5,5)));idx=nd.distance_transform_edt(inn==0,return_distances=False,return_indices=True);f3=np.where((inn==0)[...,None],f3[idx[0],idx[1]],f3)
al=cv2.GaussianBlur(al.astype(np.float32),(0,0),1.6);al=np.clip((al-70)*2.2,0,255)
guarda('carpenter',f3,al)
W=Image.new('RGB',(2100,680),(133,122,110));x=5
for n in ['cocodrilo','spidey','hilfiger','smiley','carpenter']:
    I=Image.open(f'src/prendas/{n}.webp');print(n,I.size);W.paste(I,(x,20),I);x+=I.width-(60 if I.width>450 else 0)
W.save('tmp/n.png')
