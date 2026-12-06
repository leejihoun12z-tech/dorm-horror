import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
src, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert('RGBA'); W,H = im.size
a = np.asarray(im).astype(np.float32)
rgb, al = a[...,:3], a[...,3]
lum = rgb @ np.array([.299,.587,.114],np.float32)
# 종이 테두리: 알파 경계에서 18px 안의 밝은 픽셀
solid = Image.fromarray((al>128).astype(np.uint8)*255)
inner = solid.filter(ImageFilter.MinFilter(37))
near_edge = (np.asarray(inner)==0) & (al>128)
bright = (rgb.min(-1)>228) & (al>128)
from scipy import ndimage
lab,n = ndimage.label(bright)
keep = np.unique(lab[near_edge & bright]); keep = keep[keep>0]
border = np.isin(lab, keep)
# 종이와 붙은 흰 옷으로 번지지 않게: 가장자리에서 60px 넘게 들어간 곳은 몸에서 뺌 여부를 따로 확인

# 몸: 매끈한 검정 (윤곽이 겨우 읽히게 밝기 4~26, 푸른 기 조금)
v = 4 + (lum/255.0)**1.4 * 17
body = np.stack([v*0.92, v*0.94, v*1.12],-1)
res = body.copy()
res[border] = np.array([46,46,54],np.float32)   # 테두리는 어두운 회색
o = np.dstack([res, al]).clip(0,255).astype(np.uint8)
o = Image.fromarray(o,'RGBA')
# 눈: 원본 고리 눈을 살려 금빛으로 빛나게
eyes = [(351,178,24),(431,215,24)]
extra = [(318,96,11),(478,318,15),(262,350,13),(300,1180,17),(205,640,10)] if mode=='many' else []
orig = im
glow = Image.new('RGBA',(W,H),(0,0,0,0)); gd = ImageDraw.Draw(glow)
def paste_eye(cx,cy,r,srcc):
    sx,sy,sr = srcc
    box = orig.crop((sx-sr,sy-sr,sx+sr,sy+sr)).resize((2*r,2*r),Image.LANCZOS)
    e = np.asarray(box).astype(np.float32)
    l = e[...,:3]@np.array([.299,.587,.114],np.float32)/255.0
    l = np.clip((l-0.18)/0.55,0,1)          # 고리만 밝게
    col = np.stack([255*l, 214*l, 120*l],-1)  # 팔척 색 = 호박빛
    yy,xx = np.mgrid[0:2*r,0:2*r]; d = np.hypot(xx-r+.5,yy-r+.5)/r
    m = np.clip((1.0-d)/0.18,0,1)*255
    ep = Image.fromarray(np.dstack([col,m]).clip(0,255).astype(np.uint8),'RGBA')
    o.alpha_composite(ep,(cx-r,cy-r))
    gd.ellipse((cx-r*1.5,cy-r*1.5,cx+r*1.5,cy+r*1.5),fill=(255,190,90,70))
for i,(cx,cy,r) in enumerate(eyes): paste_eye(cx,cy,r,eyes[i])
for j,(cx,cy,r) in enumerate(extra):
    if al[cy,cx]>128 and not border[cy,cx]: paste_eye(cx,cy,r,eyes[j%2])
glow = glow.filter(ImageFilter.GaussianBlur(9))
g = np.asarray(glow).copy(); g[...,3] = (g[...,3]*(al>128)).astype(np.uint8)
base = Image.alpha_composite(Image.fromarray(g,'RGBA'), Image.new('RGBA',(W,H),(0,0,0,0)))
final = Image.alpha_composite(o, Image.fromarray(g,'RGBA'))
# 눈을 빛 위에 다시
final.save(out); print(out, final.size, 'border px', int(border.sum()))
