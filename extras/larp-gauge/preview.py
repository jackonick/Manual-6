"""Renders previews of the gauge (gauge_drive.png, gauge_clutch.png) on the CPU with the shader's own math
(numpy and Pillow): python3 preview.py"""
import os, numpy as np, sys
from PIL import Image
atl=np.frombuffer(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'atlas.r8'),'rb').read(),dtype=np.uint8).reshape(160,1024).astype(np.float32)/255
def bil(px,py):
    px=px-0.5; py=py-0.5; ix=np.floor(px).astype(int); iy=np.floor(py).astype(int); fx=px-ix; fy=py-iy
    def t(x,y):
        ok=(x>=0)&(y>=0)&(x<1024)&(y<160); x2=np.clip(x,0,1023); y2=np.clip(y,0,159); return np.where(ok,atl[y2,x2],0)
    return (t(ix,iy)*(1-fx)+t(ix+1,iy)*fx)*(1-fy)+(t(ix,iy+1)*(1-fx)+t(ix+1,iy+1)*fx)*fy
def glyph(cell,at,h,px,py,pix):
    cx,cy,cw,ch=cell; ew=h*cw/ch; lx=(px-at[0])/ew; ly=(py-at[1])/h
    inside=(lx>-0.02)&(ly>-0.02)&(lx<1.02)&(ly<1.02)
    sx=pix*0.25/ew*cw; sy=pix*0.25/h*ch; ax=cx+lx*cw; ay=cy+ly*ch
    v=0.25*(bil(ax-sx,ay-sy)+bil(ax+sx,ay-sy)+bil(ax-sx,ay+sy)+bil(ax+sx,ay+sy))
    return np.where(inside,v,0)
def band(x,lo,hi,pix): return np.clip((x-lo)/pix+0.5,0,1)*np.clip((hi-x)/pix+0.5,0,1)
def render(size,rpm,red,maxk,gear,clutch,speed):
    W=int(np.ceil(size*1.22)); H=int(np.ceil(size*1.08))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)+0.5
    pix=1/size; px=xx*pix; py=yy*pix; dx=px-0.5; dy=py-0.5; r=np.hypot(dx,dy)
    ang=np.degrees(np.arctan2(dx,-dy)); START=-135; SWEEP=255; R=0.47
    t=(ang-START)/SWEEP; on=(t>=0)&(t<=1)
    WHITE=np.array([.96,.96,.96]); RED=np.array([.95,.16,.18]); GREEN=np.array([.16,.86,.5]); YEL=np.array([1,.8,.16])
    ring=YEL if clutch else GREEN
    o=np.zeros((H,W,4),np.float32)
    def over(c,a):
        a=np.clip(a,0,1)[...,None]; o[...,:3]=np.array(c)*a+o[...,:3]*(1-a); o[...,3:]=a+o[...,3:]*(1-a)
    disc=np.clip((R+0.01-r)/pix+0.5,0,1); over([0,0,0],disc*(0.16+0.16*np.clip(r/R,0,1)))
    over(WHITE,np.where(on,0.45*band(r,R-.0025,R+.0025,pix),0))
    over(RED,np.where(on&(t>=red),0.9*band(r,R-.026,R-.004,pix),0))
    m=np.round(np.clip(t,0,1)*maxk*5); tang=START+SWEEP*(m/(maxk*5)); across=np.abs(ang-tang)*np.pi/180*r
    major=np.mod(m,5)<0.5; inner=np.where(major,R-.065,R-.028); width=np.where(major,.0045,.0024)
    a=band(r,inner,R-.004,pix)*np.clip((width-across)/pix+0.5,0,1)
    isred=(m/(maxk*5))>=red
    over(RED,np.where(isred,np.where(major,.9,.5)*a,0)); over(WHITE,np.where(~isred,np.where(major,.9,.5)*a,0))
    for k in range(int(maxk)+1):
        a2=np.radians(START+SWEEP*(k/maxk)); c=(0.5+np.sin(a2)*(R-.115),0.5-np.cos(a2)*(R-.115)); h=.075; w=h*28/40
        cov=glyph((k*28,116,28,40),(c[0]-w/2,c[1]-h/2),h,px,py,pix); over(RED if k/maxk>=red else WHITE,.85*cov)
    a3=np.radians(START+SWEEP*min(max(rpm,-.02),1.04)); dirx,diry=np.sin(a3),-np.cos(a3)
    along=dx*dirx+dy*diry; acr=np.abs(dx*diry-dy*dirx); s=np.clip((along-.085)/(R-.02-.085),0,1); ins=band(along,.085,R-.02,pix); w=.0065+(.0025-.0065)*s
    over(WHITE,.22*ins*np.clip((w*3-acr)/(pix*3)+.5,0,1)); over(WHITE,.97*ins*np.clip((w-acr)/pix+.5,0,1))
    cr=.072; over([0,0,0],.55*np.clip((cr-r)/pix+.5,0,1)); over(ring,.95*band(r,cr-.006,cr+.006,pix))
    h=.10; w=h*64/112; over(ring,glyph((gear*64,0,64,112),(.5-w/2,.5-h*.52),h,px,py,pix))
    h=.30; adv=.152; right=1.19; top=1.06-h; v=int(speed); digits=3 if v>=100 else 2 if v>=10 else 1; sh=np.zeros_like(px); cv=np.zeros_like(px)
    for i in range(digits):
        dg=v%10; v//=10; at=(right-adv*(i+1)-.02,top); cell=(dg*64,0,64,112)
        cv=np.maximum(cv,glyph(cell,at,h,px,py,pix)); sh=np.maximum(sh,glyph(cell,(at[0]+.006,at[1]+.008),h,px,py,pix))
    over([0,0,0],.45*sh); over(WHITE,cv)
    lh=.075; lw=lh*128/56; over(RED,.95*glyph((768,0,128,56),(right-lw-.015,top-lh+.01),lh,px,py,pix))
    return o
def comp(o,bg):
    return o[...,:3]+bg*(1-o[...,3:])
size=240
for name,args in (("drive",(0.62,6000*.88/1000/7,7,4,False,87)),("clutch",(0.9,6000*.88/1000/7,7,3,True,52))):
    o=render(size,*args); H,W=o.shape[:2]
    yy,xx=np.mgrid[0:H,0:W]; bg=np.stack([0.42+0.15*xx/W,0.44+0.12*yy/H,0.40+0.05*xx/W],-1)
    Image.fromarray((np.clip(comp(o,bg),0,1)*255).astype(np.uint8)).save(f'gauge_{name}.png')
print("ok")
