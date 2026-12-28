# Escenarios: pared de yeso + luz con forma (ventana, follaje, persiana, focos) + piso
import numpy as np,cv2,os
from PIL import Image
W,H=540,810;rng=np.random.default_rng(7);Y,X=np.mgrid[0:H,0:W].astype(np.float32);x=X/W;y=Y/H
def ruido(s,o=5):
    t=np.zeros((H,W),np.float32);a=1
    for i in range(o):
        n=rng.random((max(2,int(H/s)),max(2,int(W/s)))).astype(np.float32);t+=a*cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC);a*=.5;s/=2
    t-=t.mean();return t/t.std()
yeso=ruido(120)*.018+ruido(16,3)*.010
def b(m,s):return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def warp(m,p):
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),(np.float32(p)*np.float32([W,H])).astype(np.float32));return cv2.warpPerspective(m.astype(np.float32),M.astype(np.float32),(W,H))
def ventana(c,f,g=.05):
    m=np.zeros((H,W));
    for i in range(c):
        for j in range(f):
            m[int((j+g)/f*H):int((j+1-g)/f*H),int((i+g)/c*W):int((i+1-g)/c*W)]=1
    return m
def hojas(n,s):
    m=np.zeros((H,W),np.float32)
    for _ in range(n):
        cx,cy=rng.random()*W,rng.random()*H*.9;a=rng.normal(35,35);l=s*rng.uniform(.6,1.4)
        cv2.ellipse(m,(int(cx),int(cy)),(int(l),int(l*.26)),a,0,360,1,-1)
    return m
def halo(cx,cy,rx,ry):return np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))
def haz(x0,x1,w0,w1):
    c=x0+(x1-x0)*y;w=w0+(w1-w0)*y;return np.clip(1-np.abs(x-c)/w,0,1)**.8
def pinta(n,base,luz,m,amb=.62,piso=.90,oscuro=.82):
    base,luz=np.array(base,float)/255,np.array(luz,float)/255
    wall=(amb+yeso)[...,None]*base
    im=wall*(1+0)+ (m*(1+yeso*2))[...,None]*luz*base*1.15
    if piso<1:
        f=np.clip((y-piso)/.004,0,1);im=im*(1-f[...,None]*(1-oscuro));im*=(1-.35*np.exp(-((y-piso)/.012)**2))[...,None]
    v=1-.38*np.clip(((x-.5)**2*1.5+(y-.45)**2*1.1),0,1);im*=v[...,None]
    im+=rng.normal(0,.007,(H,W,1));Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(f'src/escenas/{n}.webp',quality=70,method=6)
pinta('cafe',(196,164,128),(255,226,184),b(warp(ventana(2,3),[[.12,-.05],[.80,.10],[1.05,.88],[.34,.74]]),7)*.62,.60)
pinta('paseo',(172,184,186),(255,240,214),b(1-hojas(75,58)*.9,8)*.55*b(halo(.45,.4,.75,.75),5),.60)
pinta('comida',(168,170,132),(255,240,196),b(warp(1-hojas(60,54),[[-.1,-.1],[1.1,0],[1.05,1.1],[0,1]]),5)*.55,.58)
pinta('cena',(150,102,82),(255,210,164),halo(.5,.36,.50,.44)*.95+halo(.16,.70,.16,.12)*.25,.44)
pinta('cita',(168,122,116),(255,206,178),b(warp(ventana(1,9,.14),[[-.1,.02],[1.1,.16],[1.1,.92],[-.1,.74]]),5)*.62,.52)
pinta('viaje',(158,162,166),(244,248,255),b((x*.55+y>.30)&(x*.55+y<.98),14)*.55,.62,.86,.70)
pinta('concierto',(150,128,122),(255,214,190),np.clip(b(haz(.12,.42,.03,.30)+haz(.88,.58,.03,.30)+haz(.5,.5,.02,.18)*.7,6),0,1.3)*.75+halo(.5,.6,.5,.35)*.3,.26,.90,.75)
pinta('fiesta',(84,140,112),(214,255,226),halo(.5,.42,.40,.42)*1.0,.34)
F=sorted(os.listdir('src/escenas'));print(F,sum(os.path.getsize('src/escenas/'+f) for f in F))
S=Image.new('RGB',(8*230,345))
g=['tommy','penguin','polomono','axblanca','chmono','guess','ckmenta','pcafe']
for i,f in enumerate(F):
    I=Image.open('src/escenas/'+f).resize((226,339));S.paste(I,(i*230,0));q=Image.open(f'src/prendas/{g[i]}.webp');q.thumbnail((120,150));S.paste(q,(i*230+10,40),q);q=Image.open('src/prendas/pnegro.webp');q.thumbnail((100,170));S.paste(q,(i*230+115,140),q)
S.save('tmp/esc.png')
