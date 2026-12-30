# Pants A|X: de cafe a gris olivo, con renglones y ARMANI EXCHANGE en relieve. Parte de la version cafe del primer commit
import cv2,io,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
b=subprocess.check_output(['git','show','ae226e0:src/prendas/pcafe.webp'])
q=Image.open(io.BytesIO(b)).convert('RGBA');W,H=q.width*2,q.height*2
a=np.array(q.resize((W,H),Image.LANCZOS)).astype(np.float32);A=a[...,3];L=a[...,:3]@np.float32([.3,.59,.11])
Y,X=np.mgrid[0:H,0:W].astype(np.float32);suave=lambda v,x0,x1:np.clip((v-x0)/(x1-x0),0,1)
# zona de tela lisa: fuera pretina, punos y cordon
z=suave(Y,92,104)*(1-suave(Y,1176,1192))
cor=np.zeros((H,W),np.uint8)
for t in([(262,78),(360,62)],[(312,78),(290,135),(268,240),(259,335)],[(335,85),(368,140),(383,240),(387,348)],[(312,78),(258,126)]):cv2.polylines(cor,[np.int32(t)],False,255,20)
cor=cv2.GaussianBlur(cor.astype(np.float32)/255,(0,0),2)
z*=1-cor
# quita las rayas viejas y deja pliegues y costuras
liso=cv2.morphologyEx(L,cv2.MORPH_OPEN,np.ones((11,1)));liso=cv2.GaussianBlur(liso,(0,0),sigmaX=1.2,sigmaY=4)
liso=liso*z+L*(1-z);med=np.median(liso[A>200]);sh=np.clip((liso/med),.25,1.9)**.80
# estampado plano, al triple
P=40;S=3;tx=Image.new('L',(900*S,1400*S),0);d=ImageDraw.Draw(tx);f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',21*S)
for r in range(35):
    x=-200+(r*27)%172
    while x<900:
        for t,w in(('ARMANI',68),('EXCHANGE',82)):
            g=Image.new('L',(int(d.textlength(t,font=f))+4,26*S),0);ImageDraw.Draw(g).text((0,13*S),t,font=f,fill=255,anchor='lm');g=g.resize((w*S,26*S));tx.paste(g,(int(x*S),int((r*P+P/2-13)*S)),g);x+=w+18
tx=np.array(tx.resize((900,1400),Image.LANCZOS)).astype(np.float32)/255
izq=X<316;my=Y-np.where(izq,(X-0)*.045,(W-X)*.055-3)+6;mx=X+130
T=cv2.remap(tx,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)
ln=np.exp(-((((my+P/2)%P)-P/2)/1.7)**2)
rel=cv2.GaussianBlur(T,(0,0),.8);borde=rel-np.roll(np.roll(rel,2,0),1,1)
borde2=ln-np.roll(ln,3,0)
borde_tela=suave(cv2.distanceTransform((A>128).astype(np.uint8),cv2.DIST_L2,5),3,12)
k=1+z*borde_tela*(-.13*rel+.20*borde+.17*ln+.05*borde2)
rng=np.random.default_rng(4);k*=1+rng.normal(0,.018,(H,W))
v=np.clip(sh*k,0,2.1)[...,None]*np.float32([106,103,89])
o=np.dstack([np.clip(v,0,240),A]).astype(np.uint8)
I=Image.fromarray(o,'RGBA').resize((476,960),Image.LANCZOS);I.save('src/prendas/pcafe.webp',quality=82,method=6,alpha_quality=90)
