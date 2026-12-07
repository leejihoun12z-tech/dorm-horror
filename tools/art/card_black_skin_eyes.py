"""카드에서 피부·머리카락만 평면 검정으로 칠하고, 피부 위에 평면 흰 눈을 붙인다 (옷·종이 테두리는 그대로).
python card_black_skin_eyes.py <src card> <out> <cfg json> [mono]
cfg: {"skin_y":[[y0,y1],...], "hair_y":y, "main":[[cx,cy],[cx,cy]], "half":[a,b], "iris":[r,g,b],
      "extra":[[cx,cy,half_w,deg,gaze_x,gaze_y,lid],...]}   lid 0=다 뜸 … 0.5=반쯤 감음
"""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8'))
mono = len(sys.argv) > 4 and sys.argv[4] == 'mono'
im = Image.open(src).convert('RGBA'); W, H = im.size
a = np.asarray(im).astype(np.int32); R, G, B, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
yy, xx = np.mgrid[0:H, 0:W]
op = al > 128
skin_c = op & (R > 130) & (R - G >= 14) & (R - G <= 95) & (R - B >= 14) & (R - B <= 110) & (G - B >= -14) & (G - B <= 11)   # 크림색 치마(R-G 7~12 · G-B 12~20)와 가름
skin_c |= op & (R > 120) & (R < 222) & (R - G >= 30) & (R - G <= 95) & (G - B >= -14) & (G - B <= 24)   # 피부 그늘(목·치마 밑)
in_y = np.zeros((H, W), bool)
for y0, y1 in cfg['skin_y']: in_y |= (yy >= y0) & (yy < y1)
skin = skin_c & in_y
hy = cfg['hair_y']
blond = op & (yy < hy) & (R > 110) & (R >= G) & (G - B > 30)
pink = op & (yy < hy) & (R > 185) & (B > 185) & (R - G > 22) & (B - G > 14)
hair = blond | pink
paper_c = np.abs(a[..., :3] - np.array([252, 250, 245])).max(-1) <= 3
lav0 = op & (B > R + 6) & (B > G + 14)
white_fr = op & ~paper_c & (yy < hy) & (a[..., :3].min(-1) > 195) & (a[..., :3].max(-1) - a[..., :3].min(-1) < 28)   # 머리카락 가장자리 흰 띠
st = np.ones((3, 3), bool)
def tidy(m, close=4, minpx=120):
    m = ndimage.binary_closing(m, st, iterations=close)
    m = ndimage.binary_fill_holes(m)
    lab, n = ndimage.label(m)
    if n:
        sz = ndimage.sum(m, lab, range(1, n + 1)); m = np.isin(lab, 1 + np.where(sz >= minpx)[0])
    return m
skin_m = tidy(skin)
st0 = np.ones((3, 3), bool)
hair = hair | (white_fr & ndimage.binary_dilation(hair, st0, iterations=6) & ~ndimage.binary_dilation(lav0, st0, iterations=5))
head = tidy(skin_m & (yy < hy + 140) | hair, close=5)
lav = op & (B > R + 6) & (B > G + 14)                      # 곱창 끈·카디건 = 옷, 검게 안 칠함
black = (skin_m | head) & op
black &= ~(ndimage.binary_opening(lav, st, iterations=2) & ~ndimage.binary_dilation(pink, st, iterations=2))
black = ndimage.binary_dilation(black, st, iterations=1) & op
lav_o = ndimage.binary_opening(lav, st, iterations=2)
black |= ndimage.binary_dilation(head & black, st, iterations=2) & op & ~paper_c & ~lav_o & (yy < hy)      # 머리카락 가장자리 옅은 색 띠
if 'fill_y' in cfg:                                         # 옆얼굴: 윤곽선 안에 남은 밝은 피부(입술·턱 반사)를 메움
    f0, f1 = cfg['fill_y']
    lumi = a[..., :3] @ np.array([.299, .587, .114])
    light = op & ~black & (lumi > 150) & ~lav_o
    edge = ndimage.binary_dilation(~op, st, iterations=3)
    lab_l, n_l = ndimage.label(light)
    touch = np.unique(lab_l[edge & light]); ok = np.setdiff1d(np.arange(1, n_l + 1), touch)
    cand = np.isin(lab_l, ok) & (yy >= f0) & (yy < f1) & ndimage.binary_dilation(black, st, iterations=4)
    lab_c, n_c = ndimage.label(cand)
    if n_c:
        sz = ndimage.sum(cand, lab_c, range(1, n_c + 1)); cand = np.isin(lab_c, 1 + np.where(sz < 900)[0])
    black |= ndimage.binary_dilation(cand, st, iterations=1) & op & ~paper_c
    pale = op & ~paper_c & (yy >= f0) & (yy < f1) & (R > 200) & (R - G >= 6) & (G - B <= 8)             # 종이(R-G 2)보다 붉은 옅은 피부
    for _ in range(6): black |= ndimage.binary_dilation(black, st, iterations=1) & pale
skin_only = ndimage.binary_erosion(skin_m & black, st, iterations=3)   # 눈은 피부 안쪽에만

rgb = a[..., :3].astype(np.float32)
if mono:                                                    # 옷을 만화 흑백처럼
    l = rgb @ np.array([.299, .587, .114], np.float32)
    paper = np.abs(rgb - np.array([252, 250, 245])).max(-1) <= 3
    g = np.clip((l - 40) * 1.12 + 30, 0, 255)
    rgb = np.where(paper[..., None], rgb, np.stack([g, g, g * 1.02], -1))
bs = np.asarray(Image.fromarray((black * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))) > 127      # 계단 진 가장자리를 둥글게
black = (black | (bs & ~paper_c)) & op                       # 오목한 계단만 메움 (입술 같은 얇은 곳은 안 깎음)
soft_b = np.asarray(Image.fromarray((black * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)[..., None] / 255
rgb = rgb * (1 - soft_b) + np.array([9, 9, 11], np.float32) * soft_b
o = Image.fromarray(np.dstack([rgb, al]).clip(0, 255).astype(np.uint8), 'RGBA')

WHITE = np.array([244, 243, 238], np.float32); IR = np.array(cfg['iris'], np.float32)
A, Bh = cfg['half']; RR = (A * A + Bh * Bh) / (2.0 * Bh); K = RR - Bh
def main_eye(cx, cy):
    """본 눈: 원본 눈 모양 그대로, 흰자는 평면 흰색 · 눈동자는 어둡게."""
    box = np.asarray(im.crop((cx - A - 2, cy - Bh - 2, cx + A + 3, cy + Bh + 3))).astype(np.float32)[..., :3]
    h, w = box.shape[:2]; y, x = np.mgrid[0:h, 0:w]; dx, dy = x - (A + 2), y - (Bh + 2)
    m = np.clip((RR - np.maximum(np.hypot(dx, dy + K), np.hypot(dx, dy - K))) / 1.4, 0, 1)
    l = box @ np.array([.299, .587, .114], np.float32)
    sat = (box.max(-1) - box.min(-1)) / (box.max(-1) + 1)
    iris = np.clip((sat - 0.22) / 0.16, 0, 1) * (box[..., 2] > box[..., 1])
    dark = np.clip((105 - l) / 40, 0, 1)
    if cfg.get('main_by_color'):                            # 옆얼굴: 아몬드 틀 대신 그려진 흰자·눈동자 모양 그대로
        white = (box.min(-1) > 200) & (box[..., 0] - box[..., 1] < 11)
        keep = ndimage.binary_closing(white | (iris > 0.5), np.ones((3, 3), bool), iterations=2)
        m = m * np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    col = np.repeat(WHITE[None, None], h, 0).repeat(w, 1)
    col = col * (1 - iris[..., None]) + IR * iris[..., None]
    col = col * (1 - dark[..., None]) + np.array([9, 9, 11], np.float32) * dark[..., None]
    return Image.fromarray(np.dstack([col, m * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
def extra_eye(hw, deg, gx, gy, lid):
    """덧눈: 평면 흰 아몬드 + 어두운 눈동자. 4배로 그려 줄임."""
    S = 4; a_, b_ = hw * S, hw * 0.50 * S; r_ = (a_ * a_ + b_ * b_) / (2 * b_); k_ = r_ - b_
    n = int(a_ * 2 + 8 * S); c = n / 2; y, x = np.mgrid[0:n, 0:n]; dx, dy = x - c, y - c
    lens = (np.hypot(dx, dy + k_) < r_) & (np.hypot(dx, dy - k_ + lid * 2 * b_) < r_)
    ir = b_ * 0.80; px, py = gx * (a_ - ir) * 0.7, gy * b_ * 0.35 + lid * b_ * 0.5
    d = np.hypot(dx - px, dy - py)
    col = np.repeat(WHITE[None, None], n, 0).repeat(n, 1)
    col[d < ir] = IR; col[d < ir * 0.55] = (9, 9, 11)
    p = Image.fromarray(np.dstack([col, lens * 255]).astype(np.uint8), 'RGBA').rotate(deg, resample=Image.BICUBIC)
    return p.resize((n // S, n // S), Image.LANCZOS)
eyes = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for cx, cy in cfg['main']:
    p = main_eye(cx, cy); eyes.alpha_composite(p, (cx - p.width // 2, cy - p.height // 2))
ext = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for cx, cy, hw, deg, gx, gy, lid in cfg.get('extra', []):
    p = extra_eye(hw, deg, gx, gy, lid); ext.alpha_composite(p, (cx - p.width // 2, cy - p.height // 2))
syn = Image.new('RGBA', (W, H), (0, 0, 0, 0))                # 옆얼굴 본 눈: 깨끗한 아몬드로 새로 그림
for cx, cy, hw, deg, gx, gy, lid in cfg.get('main_synth', []):
    p = extra_eye(hw, deg, gx, gy, lid); syn.alpha_composite(p, (cx - p.width // 2, cy - p.height // 2))
sa = np.asarray(syn).copy(); sa[..., 3] = (sa[..., 3] * ndimage.binary_erosion(black, st, iterations=1)).astype(np.uint8)
eyes.alpha_composite(Image.fromarray(sa, 'RGBA'))
e = np.asarray(ext).copy()
soft = np.asarray(Image.fromarray((skin_only * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
e[..., 3] = (e[..., 3] * soft).astype(np.uint8)
final = Image.alpha_composite(Image.alpha_composite(o, Image.fromarray(e, 'RGBA')), eyes)
final.save(out)
if len(sys.argv) > 5: Image.fromarray((np.dstack([black, skin_only, hair]) * 255).astype(np.uint8)).save(sys.argv[5])
print(out, final.size, 'black px', int(black.sum()))
