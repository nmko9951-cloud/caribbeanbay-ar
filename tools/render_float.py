"""FLOAT 무빙 포스터 렌더러.
동심원 물결이 중심에서 천천히 퍼지며 일렁이고, 숨 쉬듯 수축·팽창하는 끊김 없는 루프를 PNG 프레임으로 그린다.

usage: python3 render_float.py OUT_DIR --fg layers/float_fg.png [--seconds 8] [--fps 30] [--preview] [--part i/n]
"""
import argparse, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1190, 1684                        # 포스터 크기
SS = 2                                   # 2배로 그린 뒤 줄여서 선을 매끄럽게
SAND = (243, 235, 221)
BLUE = (1, 66, 254)
CX, CY = 860, 1170 + 134 + 47.67         # 물결 중심 (피그마 포스터의 Ripples 위치)
STEP, MAX_R = 36, 36 * 26                # 링 간격, 가장 바깥 링 반지름
N = 480                                  # 링 하나를 그리는 점 개수

BREATH = 0.08          # 수축 폭: 포스터 크기(100%)와 92% 사이를 오간다 (위쪽 글자를 덮지 않도록 커지지는 않음)
PULSE = 6              # 바깥으로 번지는 잔물결 폭(px)


def breathe(R, s):
    """루프 한 번(s: 0→1)에 두 번 숨 쉰다. s=0에서는 포스터 모양 그대로."""
    w = 4 * math.pi * s
    return R * (1 - BREATH * (1 - math.cos(w)) / 2) + PULSE * (math.sin(w - R / 120) + math.sin(R / 120))


def ring_points(R, phase_t, Rd=None):
    """반지름 R 링의 물결 모양 외곽선. Rd는 수축·팽창이 반영된 실제 반지름."""
    Rd = R if Rd is None else Rd
    t = R / MAX_R
    A = 4 + 30 * t * t
    ph = R * 0.006
    th = np.linspace(0, 2 * np.pi, N, endpoint=False)
    r = (Rd + A * np.sin(6 * th + ph + phase_t)
           + 0.45 * A * np.sin(3 * th - ph * 1.7 + 1.2 - phase_t)
           + 0.25 * A * np.sin(11 * th + ph * 0.6 + 2 * phase_t))
    x = (CX + r * np.cos(th)) * SS
    y = (CY + r * np.sin(th)) * SS
    return list(zip(x.tolist(), y.tolist()))


def make_grain(seed):
    """포스터의 모래 질감(그레인). 실제 포스터의 밝기·거칠기에 맞춘 값."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (H, W)).astype(np.float32)
    fine = Image.fromarray(np.clip(128 + n * 22, 0, 255).astype(np.uint8))
    coarse = Image.fromarray(np.clip(128 + rng.normal(0, 1, (H // 6, W // 6)) * 30, 0, 255).astype(np.uint8))
    coarse = coarse.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    g = (np.asarray(fine, np.float32) * 0.6 + np.asarray(coarse, np.float32) * 0.4) / 255.0
    g = (g - g.mean()) / g.std()
    blot = rng.normal(0, 1, (H // 60, W // 60)).astype(np.float32)
    blot = np.asarray(Image.fromarray(((blot + 3) * 40).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                      .filter(ImageFilter.GaussianBlur(20)), np.float32) / 40 - 3
    return np.clip(0.64 + 0.15 * g + 0.03 * blot, 0, 1)


def overlay(base, g):
    """그레인을 '오버레이' 블렌드로 얹는다 (피그마의 Overlay와 같은 방식)."""
    b = base.astype(np.float32) / 255.0
    g3 = g[..., None]
    out = np.where(b < 0.5, 2 * b * g3, 1 - 2 * (1 - b) * (1 - g3))
    return (out * 255).clip(0, 255).astype(np.uint8)


def frame(i, total, grains, fg):
    s = i / total                              # 0..1 루프
    offset = 2 * STEP * s                      # 루프마다 링 두 칸만큼 퍼짐 → 색 순서 그대로 이어짐
    phase = 2 * math.pi * s
    img = Image.new('RGB', (W * SS, H * SS), SAND)
    d = ImageDraw.Draw(img)
    d.polygon(ring_points(MAX_R, phase, breathe(MAX_R, s)), fill=BLUE)   # 바깥 실루엣
    radii, k, R = [], -2, offset - 2 * STEP    # 가운데 작은 링까지 늘 채워서 루프 이음새를 없앤다
    while R < MAX_R - 2:
        radii.append((R, k)); k += 1; R += STEP
    for R, k in reversed(radii):
        if R < 3:
            continue
        d.polygon(ring_points(R, phase, breathe(R, s)), fill=BLUE if k % 2 == 0 else SAND)
    img = img.resize((W, H), Image.LANCZOS)
    out = Image.fromarray(overlay(np.asarray(img), grains[(i // 3) % len(grains)]))
    if fg is not None:
        out.paste(fg, (0, 0), fg)              # 글자·해·스탬프 레이어
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--fg', help='글자만 레이어 PNG (투명 배경)')
    ap.add_argument('--seconds', type=float, default=8)
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--preview', action='store_true', help='프레임 3장만')
    ap.add_argument('--part', default='0/1', help='병렬 렌더용: i/n 이면 n개 중 i번째 조각만')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fg = Image.open(a.fg).convert('RGBA').resize((W, H)) if a.fg else None
    grains = [make_grain(s) for s in range(3)]
    total = int(a.seconds * a.fps)
    pi_, pn = map(int, a.part.split('/'))
    idx = [0, total // 4, total // 2] if a.preview else range(pi_, total, pn)
    for i in idx:
        frame(i, total, grains, fg).save(os.path.join(a.out, f'f{i:04d}.png'))
    print('frames', len(list(idx)))
