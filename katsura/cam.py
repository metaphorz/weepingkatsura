import math
W,H=1932,2576; F=1786.0; HOR=1510.0; EYE=1.6; D=9.4
TILT=math.atan((HOR-H/2)/F); CX=-(1088-W/2)/F*D
ct,st=math.cos(TILT),math.sin(TILT)
def unproj(px,py,off):
    dx=(px-W/2)/F; dy=-(py-H/2)/F     # camera right / up, forward=1
    fy=ct-dy*st; fz=st+dy*ct
    t=(D+off)/fy
    return (CX+dx*t, off, EYE+fz*t), t
def proj(x,y,z):
    X=x-CX; Y=y+D; Z=z-EYE
    f=Y*ct+Z*st; u=-Y*st+Z*ct
    if f<.05: return None
    return W/2+F*X/f, H/2-F*u/f, f
