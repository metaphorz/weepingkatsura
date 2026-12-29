"""Rebuild the figures used by weepingkatsura.tex from the model and the finished renders.
Run from anywhere:  python docs/make_figures.py      (needs numpy, scipy, pillow; Graphviz `dot` for the diagrams)"""
import os,sys,subprocess,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(D,'..'); O=os.path.join(D,'figures'); sys.path.insert(0,R); os.makedirs(O,exist_ok=True)
from PIL import Image,ImageDraw,ImageFont
from katsura.limbs import LIMBS
from katsura import grow,cam
Z=grow.DATA; font=lambda s:ImageFont.truetype(os.path.join(R,'data','LiberationSerif-Bold.ttf'),s)
def ramp(o):
    """depth to colour: orange toward the viewer, grey at the trunk, blue away"""
    t=np.clip(o/2.2,-1,1); a=np.array((90,90,95.)); b=np.array((214,96,20.) if t<0 else (24,96,190.)); return tuple(int(v) for v in a+(b-a)*abs(t)**.6)
# 1  the trace over the photograph
im=Image.open(os.path.join(R,'reference','winter_photo.jpg')).convert('RGB'); im=Image.blend(im,Image.new('RGB',im.size,'white'),.42); d=ImageDraw.Draw(im)
for k,v in LIMBS.items():
    for a,b in zip(v,v[1:]): d.line([a[:2],b[:2]],fill=ramp((a[2]+b[2])/2),width=max(5,int(a[3]*.9)))
    for p in v: d.ellipse([p[0]-3,p[1]-3,p[0]+3,p[1]+3],fill='white')
im.crop((0,200,1932,2060)).resize((1100,1059),Image.LANCZOS).save(os.path.join(O,'trace.jpg'),quality=90)
# 2  growth in stages, seen from the front and from the side
W,H,S=640,640,3; PX=57*S
def panel(layers,axis,title):
    im=Image.new('RGB',(W*S,H*S),'white'); d=ImageDraw.Draw(im); d.line([(0,(H-46)*S),(W*S,(H-46)*S)],fill='#c9c2b4',width=2*S)
    for n,p,r,col,thin in layers:
        o=np.r_[0,np.cumsum(n)]; q=np.c_[W*S/2+p[:,axis]*PX,(H-46)*S-p[:,2]*PX]
        for i in range(len(n)):
            a,b=o[i],o[i+1]; c=col(i) if callable(col) else col
            if thin: d.line([tuple(x) for x in q[a:b]],fill=c,width=thin)
            else:
                for j in range(a,b): w=max(1.5,r[j]*PX); d.ellipse([q[j][0]-w,q[j][1]-w,q[j][0]+w,q[j][1]+w],fill=c)
                d.line([tuple(x) for x in q[a:b]],fill=c,width=3)
    im=im.resize((W,H),Image.LANCZOS); ImageDraw.Draw(im).text((14,10),title,font=font(25),fill='#2d2a26'); return im
hid=lambda i:'#c0622a' if str(Z['names'][i]).startswith('hid') else '#33302c'
L=(Z['ln'],Z['lp'],Z['lr'],hid,0); B=(Z['bn'],Z['bp'],Z['br'],'#7d736a',3); T=(Z['tn'],Z['tp'],Z['tr'],'#b3a59b',1)
G=[panel([L],0,'Limbs, front'),panel([B,L],0,'+ branches'),panel([T,B,L],0,'+ twigs'),panel([L],1,'Limbs, side (viewer at left)'),panel([B,L],1,'+ branches'),panel([T,B,L],1,'+ twigs')]
S2=Image.new('RGB',(3*W,2*H),'white'); [S2.paste(g,((i%3)*W,(i//3)*H)) for i,g in enumerate(G)]; S2.save(os.path.join(O,'growth.png'))
# 3  renders and photographs, sized for print
def put(src,name,w,crop=None):
    i=Image.open(os.path.join(R,src)).convert('RGB'); i=i.crop(crop) if crop else i; i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).save(os.path.join(O,name),quality=90)
put('renders/four_seasons_all_rendered.jpg','four_seasons.jpg',1500); put('reference/winter_photo.jpg','winter_photo.jpg',900); put('renders/01_reference_view_winter.png','winter_model.jpg',900)
put('reference/label_photo.jpg','label_photo.jpg',900); put('renders/02_label_and_buds_winter.png','label_model.jpg',900); put('renders/03_trunk_and_wound_winter.png','trunk_model.jpg',900); put('renders/06_bud_macro_winter.png','buds_model.jpg',1100)
# 4  diagrams
for n in('pipeline','nodes'): subprocess.run(['dot','-Tpng','-Gdpi=220',os.path.join(O,n+'.dot'),'-o',os.path.join(O,n+'.png')],check=True)
print(sorted(os.listdir(O)))
