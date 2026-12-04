"""RUSH / WAVE 무빙 포스터 렌더러.
RUSH: 사선 물길이 런닝머신처럼 5시 → 10시 방향으로 계속 밀려 올라간다. 코랄 물길은 10시로 사라지면 5시에서 다시 나온다. (12초 루프)
WAVE: 가운데 튜브(물결)가 물길을 따라 2시 → 7시로 떠내려가며 천천히 한 바퀴 구르고, 7시로 사라지면 2시에서 다음 튜브가 들어온다.
      물길은 제자리에 있고 튜브가 지나가는 곳만 비켜 흐른다. (16초 루프)

usage: python3 render_rw.py rush OUT_DIR --fg layers/rush_fg.png [--preview] [--part i/n]
       python3 render_rw.py wave OUT_DIR --fg layers/wave_fg.png [--preview] [--part i/n]
"""
import argparse, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_float import make_grain, overlay, W, H, SAND, BLUE

SS = 2
CORAL = (255, 107, 74)
A30 = -30 * math.pi / 180
U = np.array([math.cos(A30), math.sin(A30)])      # 물길 방향 (2시 쪽)
NN = np.array([-math.sin(A30), math.cos(A30)])    # 물길에 수직 (5시 쪽)

# ---------------------------------------------------------------- RUSH
RUSH_D = (-279.5, -198.8)   # 원래 생성 위치 → 현재 포스터로 옮긴 양 (피그마에서 잰 값)
RUSH_CORAL = 38             # 포스터에서 코랄인 물길 번호
RUSH_CLIP_Y = 466           # 물길 영역이 시작하는 높이 (그 위는 하늘)
RUSH_PERIOD = 36            # 코랄이 다시 나오는 간격(물길 수). 화면에 보이는 물길은 약 35줄이라 코랄은 늘 한 줄만 보인다
RUSH_SECONDS = 12           # 1초에 물길 3줄씩 지나간다 (36줄 / 12초)


def rush_line_at(kk):
    """연속 번호 kk의 물길 (포스터를 만들 때 쓴 식과 같다)."""
    c = np.array([1190 / 2, (1684 - 600) / 2]); L = 1500; sp = 46; amp = 24; lam = 430
    s = np.linspace(-L, L, 301)
    o = kk * sp + amp * np.sin(2 * np.pi * s / lam + kk * 0.32) + 0.35 * amp * np.sin(2 * np.pi * s / (lam * 0.43) - kk * 0.5)
    return c[None, :] + s[:, None] * U[None, :] + o[:, None] * NN[None, :]


def rush_frame(i, total, grains, fg, offsets=None):
    t = i / total
    img = Image.new('RGB', (W * SS, H * SS), SAND); d = ImageDraw.Draw(img)
    dx, dy = RUSH_D
    shift = RUSH_PERIOD * t                                      # t=1에서 정확히 코랄 한 주기만큼 이동 → 끊김 없는 루프
    for idx in range(14, 64 + RUSH_PERIOD):
        kk = (idx - 33) - shift                                  # 10시 방향으로 밀려 올라감
        slot = kk + 33                                           # 지금 차지한 포스터상의 자리
        if slot < 14 or slot > 63:
            continue
        w = 25 + (20 - 25) * min(1.0, max(0.0, (slot - 45) / 8))   # 아래쪽으로 갈수록 살짝 가늘게 (포스터와 같게)
        p = rush_line_at(kk) + np.array([dx, dy + 600])
        if (idx - RUSH_CORAL) % RUSH_PERIOD == 0:
            draw_line(d, p, CORAL, 22)
        else:
            draw_line(d, p, BLUE, w)
    return finish(img, RUSH_CLIP_Y, grains, i, fg)

# ---------------------------------------------------------------- WAVE
# 피그마에서 읽은 WAVE 물길별 위치(bbox 좌상단). 지운 물길(19, 30, 34, 36, 49, 50)은 없다.
WAVE_FIG = {76:(-47,1843),75:(-66,1802),74:(-85,1758),73:(-104,1712),72:(-125,1665),71:(-147,1619),70:(-171,1573),69:(-197,1529),
 68:(-225,1486),67:(-253,1445),66:(-282,1405),65:(-310,1366),64:(-336,1326),63:(-361,1288),62:(-384,1249),61:(-405,1211),60:(-425,1173),
 59:(-444,1136),58:(-464,1100),57:(-484,1065),56:(-505,1029),55:(-527,991),54:(-550,952),53:(-574,910),52:(-598,865),51:(-623,817),
 48:(-662,703),47:(-687,645),46:(-699,596),45:(-731,552),44:(-768,514),43:(-795,469),42:(-832,434),41:(-869,401),40:(-904,362),
 39:(-926,314),38:(-943,279),37:(-971,237),35:(-1005,157),33:(-1036,71),32:(-1070,19),31:(-1102,-33),29:(-1141,-107),28:(-1179,-157),
 27:(-1209,-202),26:(-1239,-245),25:(-1267,-289),24:(-1291,-331),23:(-1316,-373),22:(-1338,-413),21:(-1359,-449),20:(-1379,-484),
 18:(-1418,-547),17:(-1440,-582),16:(-1462,-618),15:(-1484,-658),14:(-1507,-701),13:(-1529,-747),12:(-1552,-795),11:(-1575,-845),
 10:(-1599,-895),9:(-1624,-942),8:(-1649,-988),7:(-1676,-1029),6:(-1703,-1068),5:(-1730,-1103),4:(-1756,-1137),3:(-1782,-1169),
 2:(-1805,-1202),1:(-1827,-1236)}
WAVE_D = (-44.8, 157.4)     # 튜브(링 묶음) 위치 보정
WAVE_CORAL = 33             # 코랄 물길 번호
WAVE_CLIP_Y = 465
WAVE_C0 = np.array([760.0, 1080 - 330]); WAVE_RC = 410.0   # 튜브 중심과 반지름 (생성 좌표)
WAVE_WIN = (1.6, 2.6)       # 튜브가 물길을 밀어내는 범위 (물길 방향 거리, 반지름 배수)
WAVE_SPACING = 2 * WAVE_WIN[1]   # 튜브 사이 간격: 한 튜브가 7시로 나가면 다음 튜브가 2시에서 들어온다
WAVE_TURNS = 1              # 루프 한 번에 튜브가 도는 바퀴 수 (시계 반대 방향)
WAVE_SECONDS = 16


def _smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def _solveO(sr, c, Rc):
    """원 둘레를 비켜 흐르는 물길(유선)의 높이: o*(1-Rc²/(s²+o²)) = c 를 이분법으로 푼다."""
    lo = np.sqrt(np.maximum(Rc * Rc - sr * sr, 0)) + 1e-6; hi = c + Rc * 2 + 10
    for _ in range(50):
        m = (lo + hi) / 2; f = m * (1 - Rc * Rc / (sr * sr + m * m)) - c
        hi = np.where(f > 0, m, hi); lo = np.where(f > 0, lo, m)
    return (lo + hi) / 2


def wave_lines(tubes):
    """튜브 위치(tubes: C0에서 U 방향 거리 목록)에 맞춰 비켜 흐르는 물길들."""
    Rc = WAVE_RC; L = 1900; sp = 46; amp = 22; lam = 430
    s = np.linspace(-L, L, 601)
    out = {}
    for k in WAVE_FIG:
        kk = k - 39
        base = (kk + 0.5) * sp; sc = min(1, abs(base) / sp)
        c = base + sc * (amp * np.sin(2 * np.pi * s / lam + kk * 0.32) + 0.35 * amp * np.sin(2 * np.pi * s / (lam * 0.43) - kk * 0.5))
        sg = np.where(c >= 0, 1, -1); ac = np.abs(c)
        if tubes is None:                                   # 포스터 원본 모양 (튜브 하나, 영향 범위 제한 없음)
            o = sg * _solveO(s, ac, Rc)
        else:
            o = c.copy()
            for a in tubes:
                sr = s - a
                wgt = 1 - _smooth((np.abs(sr) / Rc - WAVE_WIN[0]) / (WAVE_WIN[1] - WAVE_WIN[0]))
                if wgt.max() <= 0:
                    continue
                o += (sg * _solveO(sr, ac, Rc) - c) * wgt
        out[k] = WAVE_C0[None, :] + s[:, None] * U[None, :] + o[:, None] * NN[None, :]
    return out


def wave_rings(ring_t=0.0):
    rings = []; maxR = WAVE_RC - 40; step = 36; i = 0; R = maxR
    th = np.linspace(0, 2 * np.pi, 361)
    while R > 0:
        t = R / maxR; A = 3 + 16 * t; ph = R * 0.012
        r = R + A * np.sin(5 * th + ph + ring_t) + 0.4 * A * np.sin(3 * th - ph * 1.6 + 1.1 - ring_t)
        rings.append((i, np.stack([WAVE_C0[0] + r * np.cos(th), WAVE_C0[1] + r * np.sin(th)], 1))); i += 1; R -= step
    return rings


def wave_frame(i, total, grains, fg, offsets):
    t = i / total
    img = Image.new('RGB', (W * SS, H * SS), SAND); d = ImageDraw.Draw(img)
    P = WAVE_SPACING * WAVE_RC
    tubes = [(n - t) * P for n in (-1, 0, 1)]               # 시간이 갈수록 7시 쪽으로
    lines = wave_lines(tubes)
    for k in sorted(WAVE_FIG, reverse=True):
        dx, dy = offsets[k]
        coral = k == WAVE_CORAL
        draw_line(d, lines[k] + np.array([dx, dy + 330]), CORAL if coral else BLUE, 27 if coral else 25)

    rings = wave_rings(ring_t=2 * math.pi * t)
    dx, dy = WAVE_D; oy = dy + 330
    pr = WAVE_RC - 14
    breathe = 1 + 0.025 * math.sin(2 * math.pi * t)           # 링이 살짝 숨 쉬듯
    th = -2 * math.pi * WAVE_TURNS * t                          # 튜브 회전
    rot = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    rings = [(idx, (pts - WAVE_C0) @ rot.T + WAVE_C0) for idx, pts in rings]
    for a in tubes:
        cx, cy = WAVE_C0 + a * U + np.array([dx, oy])
        if cx + pr < -10 or cx - pr > W + 10 or cy + pr < WAVE_CLIP_Y - 10 or cy - pr > H + 10:
            continue
        d.ellipse(((cx - pr) * SS, (cy - pr) * SS, (cx + pr) * SS, (cy + pr) * SS), fill=SAND)
        for idx, pts in rings[:10]:
            col = SAND if idx % 2 == 1 else (CORAL if idx == 4 else BLUE)
            q = (pts - WAVE_C0) * breathe + np.array([cx, cy])
            d.polygon([(float(x) * SS, float(y) * SS) for x, y in q], fill=col)
    return finish(img, WAVE_CLIP_Y, grains, i, fg)

# ---------------------------------------------------------------- 공통


def draw_line(d, pts, col, w):
    p = [(float(x) * SS, float(y) * SS) for x, y in pts]
    d.line(p, fill=col, width=int(round(w * SS)), joint='curve')
    r = w * SS / 2
    for x, y in (p[0], p[-1]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def finish(img, clip_y, grains, i, fg):
    img = img.resize((W, H), Image.LANCZOS)
    a = np.asarray(img).copy()
    a[:clip_y] = SAND                                    # 패턴 영역 위쪽은 하늘(베이지)
    out = Image.fromarray(overlay(a, grains[(i // 3) % len(grains)]))
    out.paste(fg, (0, 0), fg)
    return out


def static_offsets(kind):
    """WAVE 물길마다 피그마의 실제 위치에 맞추는 보정값."""
    if kind == 'rush':
        return None
    lines = wave_lines(None)
    return {k: (fx - lines[k][:, 0].min(), fy - (lines[k][:, 1].min() + 330)) for k, (fx, fy) in WAVE_FIG.items()}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kind', choices=['rush', 'wave'])
    ap.add_argument('out')
    ap.add_argument('--fg', required=True, help='글자만 레이어 PNG (투명 배경)')
    ap.add_argument('--seconds', type=float, help='기본: RUSH 12초, WAVE 16초')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--preview', action='store_true', help='프레임 3장만')
    ap.add_argument('--part', default='0/1', help='병렬 렌더용: i/n 이면 n개 중 i번째 조각만')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    fg = Image.open(a.fg).convert('RGBA').resize((W, H))
    grains = [make_grain(s) for s in range(3)]
    secs = a.seconds or (RUSH_SECONDS if a.kind == 'rush' else WAVE_SECONDS)
    total = int(secs * a.fps)
    offs = static_offsets(a.kind)
    fn = rush_frame if a.kind == 'rush' else wave_frame
    pi_, pn = map(int, a.part.split('/'))
    idx = [0, total // 4, total // 2] if a.preview else range(pi_, total, pn)
    for i in idx:
        fn(i, total, grains, fg, offs).save(os.path.join(a.out, f'f{i:04d}.png'))
    print('frames', len(list(idx)))
