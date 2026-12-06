"""카드를 「검정 + 눈 여러 개」로 바꾼다 (④ 최대치 시험판 · 그 아이 눈 모양을 그대로 씀).
python card_black_manyeyes.py <src card> <out> <eyes json>
eyes json: {"main":[[cx,cy],[cx,cy]], "half":[a,b], "extra":[[cx,cy,scale,deg,src],...], "iris":[r,g,b], "white":[r,g,b]}
"""
import sys, json, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8'))
im = Image.open(src).convert('RGBA'); W, H = im.size
a = np.asarray(im).astype(np.float32); rgb, al = a[..., :3], a[..., 3]
lum = rgb @ np.array([.299, .587, .114], np.float32)
solid = Image.fromarray((al > 128).astype(np.uint8) * 255)
near_edge = (np.asarray(solid.filter(ImageFilter.MinFilter(37))) == 0) & (al > 128)
paper = rgb[near_edge & (al > 250)]; paper = np.median(paper, 0)          # 종이 색은 카드마다 한 가지
bright = (np.abs(rgb - paper).max(-1) <= 3) & (al > 128)        # 흰 옷·피부로 번지지 않게 종이 색만
lab, _ = ndimage.label(bright)
keep = np.unique(lab[near_edge & bright]); keep = keep[keep > 0]
border = np.isin(lab, keep)
v = 4 + (lum / 255.0) ** 1.4 * 17
res = np.stack([v * 0.92, v * 0.94, v * 1.12], -1)
res[border] = (46, 46, 54)
o = Image.fromarray(np.dstack([res, al]).clip(0, 255).astype(np.uint8), 'RGBA')

A, B = cfg['half']; R = (A * A + B * B) / (2.0 * B); K = R - B
IR, WH = np.array(cfg['iris'], np.float32), np.array(cfg['white'], np.float32)
def eye_patch(cx, cy):
    """원본 눈을 아몬드 모양으로 떼어 빛나는 눈으로 칠한다."""
    x0, y0 = cx - A - 2, cy - B - 2
    box = np.asarray(im.crop((x0, y0, cx + A + 3, cy + B + 3))).astype(np.float32)[..., :3]
    h, w = box.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; dx, dy = xx - (A + 2), yy - (B + 2)
    d = np.maximum(np.hypot(dx, dy + K), np.hypot(dx, dy - K))
    m = np.clip((R - d) / 1.6, 0, 1)
    l = box @ np.array([.299, .587, .114], np.float32)
    mx, mn = box.max(-1), box.min(-1); sat = (mx - mn) / (mx + 1)
    iris = np.clip((sat - 0.22) / 0.18, 0, 1) * (box[..., 2] > box[..., 1])
    dark = np.clip((95 - l) / 40, 0, 1)
    col = WH[None, None] * (0.80 + 0.20 * l[..., None] / 255)
    col = col * (1 - iris[..., None]) + IR[None, None] * (0.75 + 0.5 * (l[..., None] / 255)) * iris[..., None]
    col = col * (1 - dark[..., None]) + np.array([6, 6, 10], np.float32) * dark[..., None]
    return Image.fromarray(np.dstack([col, m * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
mains = [eye_patch(cx, cy) for cx, cy in cfg['main']]
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); eyes = Image.new('RGBA', (W, H), (0, 0, 0, 0))
def put(p, cx, cy):
    if not (0 <= cx < W and 0 <= cy < H) or al[cy, cx] < 128 or border[cy, cx]: print('skip', cx, cy); return
    eyes.alpha_composite(p, (cx - p.width // 2, cy - p.height // 2))
    g = Image.new('RGBA', p.size, tuple(int(c) for c in IR) + (0,)); g.putalpha(p.getchannel('A').point(lambda t: int(t * 0.55)))
    pad = Image.new('RGBA', (p.width + 40, p.height + 40), (0, 0, 0, 0)); pad.paste(g, (20, 20))
    glow.alpha_composite(pad.filter(ImageFilter.GaussianBlur(max(3, p.width / 9))), (max(0, cx - pad.width // 2), max(0, cy - pad.height // 2)))
for p, (cx, cy) in zip(mains, cfg['main']): put(p, cx, cy)
for cx, cy, s, deg, k in cfg.get('extra', []):
    p = mains[k]; p = p.resize((max(6, round(p.width * s)), max(4, round(p.height * s))), Image.LANCZOS).rotate(deg, expand=True, resample=Image.BICUBIC)
    put(p, cx, cy)
g = np.asarray(glow).copy(); g[..., 3] = (g[..., 3] * ((al > 128) & ~border)).astype(np.uint8)
final = Image.alpha_composite(Image.alpha_composite(o, Image.fromarray(g, 'RGBA')), eyes)
final.save(out); print(out, final.size)
