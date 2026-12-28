import cv2,numpy as np,onnxruntime as ort,os
from PIL import Image
src='fotos/inventario.jpg'
im=np.array(Image.open(src).convert('RGB'))
B=dict(hoodie=(91,66,429,507),chcafe=(435,151,753,505),ea7=(765,157,1061,504),penguin=(1049,157,1342,488),poloraya=(1341,157,1627,488),poloblanca=(1630,163,1912,489),polocafe=(1917,158,2205,488),tommy=(2205,157,2491,488),
axblanca=(121,582,445,919),ckmono=(464,582,787,920),ckazul=(802,578,1127,919),ckamarilla=(1143,582,1464,918),guess=(1475,579,1803,919),ckmenta=(1813,581,2131,918),marino=(2139,581,2459,919),
cargo=(171,965,399,1397),pnegro=(512,965,735,1396),pmarino=(851,965,1075,1396),pcafe=(1190,965,1411,1396),golden=(1525,1022,1795,1350),lacoste=(1853,1012,2119,1357),on=(2171,1013,2446,1361))
s=ort.InferenceSession('fotos/isnet.onnx');os.makedirs('src/prendas',exist_ok=True)
for k,(x0,y0,x1,y1) in B.items():
    c=im[y0:y1,x0:x1];h,w=c.shape[:2];S=int(max(h,w)*1.12)
    p=np.full((S,S,3),255,np.uint8);oy,ox=(S-h)//2,(S-w)//2;p[oy:oy+h,ox:ox+w]=c
    x=cv2.resize(p,(1024,1024),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    x=(x/max(x.max(),1e-6)-.5).transpose(2,0,1)[None]
    m=s.run(None,{s.get_inputs()[0].name:x})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    # refinar a 2x, endurecer borde
    U=S*2;a=cv2.resize(m,(U,U),interpolation=cv2.INTER_CUBIC);a=np.clip((a-.35)/.45,0,1)
    n,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8))
    for i in range(1,n):
        if st[i,4]<U*U*.01:a[l==i]=0
    rgb=cv2.resize(p,(U,U),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    # quitar halo blanco: propagar color interior al borde
    inn=(a>.98).astype(np.uint8);inn=cv2.erode(inn,np.ones((3,3)),iterations=2)
    from scipy import ndimage as nd
    idx=nd.distance_transform_edt(inn==0,return_distances=False,return_indices=True)
    fill=rgb[idx[0],idx[1]];rgb=np.where((inn==0)[...,None],fill,rgb)
    ys,xs=np.where(a>.05);b=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1))
    o=np.dstack([np.clip(rgb[b],0,255),a[b]*255]).astype(np.uint8)
    I=Image.fromarray(o,'RGBA');I.thumbnail((560,640),Image.LANCZOS);I.save(f'src/prendas/{k}.webp',quality=82,method=6,alpha_quality=90)
W=Image.new('RGB',(8*230,3*300),'#18181b')
for i,k in enumerate(B):
    I=Image.open(f'src/prendas/{k}.webp');I.thumbnail((215,280));W.paste(I,(i%8*230+8,i//8*300+8),I)
W.save('tmp/sheet.png');print(sum(os.path.getsize('src/prendas/'+f) for f in os.listdir('src/prendas')))
