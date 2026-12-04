# CARIBBEANBAY AR 무빙 포스터 사이트

캐리비안베이 브랜드 리브랜딩 과제의 결과물. 휴대폰 카메라로 FLOAT · RUSH · WAVE 포스터를 비추면 포스터가 움직이고,
파크 맵과 '오늘의 포토 카드'도 볼 수 있는 웹페이지. GitHub Pages로 배포: https://nmko9951-cloud.github.io/caribbeanbay-ar/
(main 브랜치에 push하면 1~2분 뒤 자동 반영)

## 구조
- `index.html` — 화면 전부 (첫 화면 / 카메라 AR / 영상 보기 / 파크 맵 / 포토 카드). CSS·JS가 한 파일에 있음
- `photocard.js` — 포토 카드: 사진 3칸 + 날짜 + 한 줄의 기억을 canvas로 합성해 저장·공유. 칸 좌표는 `photocard.jpg`(1440×2303) 기준
- `lib/` — A-Frame 1.5.0, MindAR 1.2.5 (CDN 대신 직접 포함. 수정하지 말 것)
- `targets.mind` — 세 포스터 인식 파일. 순서 FLOAT 0, RUSH 1, WAVE 2
- `*.mp4` — 포스터 위에 겹치는 루프 영상 (1190×1684)
- `tools/` — 영상·인식 파일을 만드는 프로그램. 자세한 건 `tools/README.md`

## 지켜야 할 것
- 화면 문구는 한국어, 친근한 존댓말. 디자인 토큰: --sand #F3EBDD, --ink #1C1C2E, --blue #0142FE, --coral #FF6B4A
- `body` 배경은 투명이어야 함. MindAR가 카메라 영상을 body 뒤(z-index -2)에 붙이기 때문에, 배경을 칠하면 카메라 화면이 가려짐
- RUSH는 반복 무늬라 인식이 튐 → `smooth-follow` 컴포넌트가 위치를 부드럽게 따라감. 지우지 말 것
- 포토 카드 사진은 서버로 보내지 않음 (휴대폰 안에서만 처리)
- 포토 카드 공유는 Web Share API(공유 창)로 인스타그램·카카오톡에 보냄. 아이폰은 버튼을 누른 그 순간에만 공유 창을 열어 주므로,
  카드 이미지는 바뀔 때마다 미리 만들어 두고(`scheduleExport`) 누르면 바로 `navigator.share`. 공유 창이 없으면 이미지 내려받기로 대체
- 카드 미리보기 위의 `.pchit`(사진 칸 터치 영역): 빈 칸은 `touch-action: pan-y`(스크롤 가능), 사진 든 칸만 `none`(끌어서 위치 조정).
  미리보기 전체를 `none`으로 막으면 아이폰에서 스크롤이 안 됨
- 아이폰 사파리가 주 사용 환경. 카카오톡·인스타 앱 안 브라우저에서는 카메라가 안 되어 안내 문구를 띄움

## 확인 방법
- 로컬: 저장소 맨 위에서 `python3 -m http.server 8000` → http://localhost:8000 (카메라는 https 또는 localhost에서만 동작)
- `?smooth=0` 을 붙이면 부드럽게 따라가기를 끈 상태로 비교 가능
