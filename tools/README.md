# tools — 무빙 포스터 영상과 카메라 인식 파일 만들기

사이트(저장소 맨 위 폴더)에서 쓰는 `float.mp4` · `rush.mp4` · `wave.mp4` 와 `targets.mind` 를 만드는 프로그램이에요.

## 폴더
| 파일 | 하는 일 |
|---|---|
| `layers/*_poster.png` | 피그마에서 내보낸 포스터 전체 (1190×1684). 카메라 인식 파일을 만들 때 써요 |
| `layers/*_fg.png` | 같은 포스터에서 물결을 뺀 **글자·해·스탬프만** 있는 투명 PNG. 영상 맨 위에 얹혀요 |
| `render_float.py` | FLOAT: 동심원이 퍼지며 일렁이고 숨 쉬듯 수축·팽창 (8초 루프) |
| `render_rw.py` | RUSH: 물길이 5시→10시로 런닝머신처럼 흐름 (12초) / WAVE: 튜브가 2시→7시로 떠내려가며 회전 (16초) |
| `make_videos.sh` | 위 두 프로그램으로 프레임을 그리고 mp4로 묶어 사이트 영상까지 교체 |
| `target/compile.mjs` | 포스터 PNG 3장으로 `targets.mind`(카메라 인식 파일)를 만듦 |

## 필요한 것
- Python 3 + `pip install numpy pillow`
- ffmpeg
- Node.js 18 이상 (인식 파일 만들 때만)

## 자주 하는 일
**포스터 글자·해 위치만 바뀌었을 때** → 피그마에서 `다운로드_2/4/6_…_글자` 를 PNG 1x로 내보내 `layers/*_fg.png` 를 바꾸고
```bash
bash tools/make_videos.sh            # 셋 다
bash tools/make_videos.sh rush       # 하나만
```

**포스터 모양이 바뀌었을 때 (QR 추가 등)** → `layers/*_poster.png` 를 바꾸고 인식 파일도 다시 만들어요
```bash
cd tools/target
npm install --ignore-scripts         # 처음 한 번
npm run build                        # → 저장소 맨 위 targets.mind 를 덮어씀
```
순서는 꼭 FLOAT, RUSH, WAVE. 사이트의 `targetIndex` 0·1·2와 맞아야 해요.

**움직임 조절** (숫자만 바꾸고 다시 만들면 돼요)
- FLOAT 수축 폭: `render_float.py` 의 `BREATH` (0.08 = 8%)
- RUSH 속도: `render_rw.py` 의 `RUSH_SECONDS` (작을수록 빠름. `RUSH_PERIOD` 줄 수가 이 시간에 지나감)
- WAVE 회전: `WAVE_TURNS` (루프당 바퀴 수), 속도: `WAVE_SECONDS`

**물결·물길 모양 자체가 바뀌었을 때** → 렌더러 안의 위치 값(`CX, CY`, `RUSH_D`, `WAVE_FIG`, `WAVE_D`)은 피그마 레이어 위치에서 잰 값이에요. 새로 재야 해요.

## 확인
`--preview` 를 붙이면 프레임 3장만 그려서 빠르게 볼 수 있어요.
```bash
python3 tools/render_rw.py wave /tmp/p --fg tools/layers/wave_fg.png --preview
```
