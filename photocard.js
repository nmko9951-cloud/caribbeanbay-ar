// 오늘의 포토 카드: 방문객이 고른 사진을 카드 틀의 세 칸에 넣고, 오늘 날짜와 한 줄의 기억을 얹어
// 한 장의 이미지로 저장·공유한다. 사진은 휴대폰 안(이 페이지)에서만 쓰이고 어디로도 전송되지 않는다.
(() => {
  const $ = id => document.getElementById(id);
  const W = 1440, H = 2303;                                   // photocard.jpg 크기
  const SLOTS = [                                             // 사진 칸 (틀에서 잰 흰 칸의 위치)
    { key: 'float', label: '1.FLOAT', x: 128, y: 408, w: 506, h: 586 },
    { key: 'rush',  label: '2.RUSH',  x: 784, y: 408, w: 506, h: 586 },
    { key: 'wave',  label: '3.WAVE',  x: 128, y: 1240, w: 1173, h: 586 },
  ];
  const INK = '#1C1C2E', BG = '#FCF1D8', BLUE = '#0142FE';
  const DATE = { x: 76, base: 2075, size: 57 };               // 원래 날짜 자리
  const MEMO = { x: 78, base: 2206, max: 950, size: 38 };     // 밑줄(y 2225) 바로 위

  const cv = $('pc'), ctx = cv.getContext('2d');
  cv.width = W; cv.height = H;
  const tpl = new Image(); tpl.src = 'photocard.jpg';
  const photos = {};                                          // key → { img, ox, oy } (ox/oy: 칸 안에서 사진 위치 0~1)
  let target = null;

  const today = () => {
    const d = new Date(); const p = n => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
  };
  $('pcDate').value = today();

  function cover(img, s, ox, oy) {                            // 칸을 꽉 채우도록 자르기 (ox, oy로 보이는 부분 이동)
    const r = Math.max(s.w / img.width, s.h / img.height);
    const dw = img.width * r, dh = img.height * r;
    return { dx: s.x - (dw - s.w) * ox, dy: s.y - (dh - s.h) * oy, dw, dh };
  }

  function draw(forExport, quiet) {
    if (!tpl.complete || !tpl.naturalWidth) return;
    ctx.drawImage(tpl, 0, 0, W, H);
    for (const s of SLOTS) {
      const p = photos[s.key];
      ctx.save(); ctx.beginPath(); ctx.rect(s.x, s.y, s.w, s.h); ctx.clip();
      if (p) {
        const c = cover(p.img, s, p.ox, p.oy);
        ctx.drawImage(p.img, c.dx, c.dy, c.dw, c.dh);
      } else if (!forExport) {                                 // 미리보기에서만: 빈 칸 안내
        ctx.fillStyle = '#F4F1EA'; ctx.fillRect(s.x, s.y, s.w, s.h);
        ctx.strokeStyle = 'rgba(28,28,46,.35)'; ctx.setLineDash([18, 14]); ctx.lineWidth = 4;
        ctx.strokeRect(s.x + 22, s.y + 22, s.w - 44, s.h - 44); ctx.setLineDash([]);
        ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = `700 64px 'Noto Sans KR', sans-serif`; ctx.fillText('+', s.x + s.w / 2, s.y + s.h / 2 - 40);
        ctx.font = `700 36px 'Noto Sans KR', sans-serif`; ctx.fillText(`${s.label} 사진 넣기`, s.x + s.w / 2, s.y + s.h / 2 + 30);
      }
      ctx.restore();
    }
    // 날짜
    const dv = ($('pcDate').value || today()).replaceAll('-', '.');
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = INK;
    ctx.font = `700 ${DATE.size}px 'Noto Sans KR', sans-serif`;
    if ('letterSpacing' in ctx) ctx.letterSpacing = '-1px';
    ctx.fillText(dv, DATE.x, DATE.base);
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
    // 한 줄의 기억
    const memo = $('pcMemo').value.trim();
    if (memo) {
      let size = MEMO.size; ctx.font = `500 ${size}px 'Noto Sans KR', sans-serif`;
      while (ctx.measureText(memo).width > MEMO.max && size > 22) { size -= 2; ctx.font = `500 ${size}px 'Noto Sans KR', sans-serif`; }
      ctx.fillText(memo, MEMO.x, MEMO.base);
    } else if (!forExport) {
      ctx.fillStyle = 'rgba(28,28,46,.35)'; ctx.font = `500 ${MEMO.size}px 'Noto Sans KR', sans-serif`;
      ctx.fillText('오늘의 한 줄을 적어 보세요', MEMO.x, MEMO.base);
    }
    if (!forExport && !quiet) updateChips();
  }

  function updateChips() {
    document.querySelectorAll('#pcSlots button').forEach(b => {
      const on = !!photos[b.dataset.k]; b.classList.toggle('on', on);
      b.querySelector('em').textContent = on ? '바꾸기' : '사진 넣기';
    });
    const n = Object.keys(photos).length;
    ['pcInsta', 'pcKakao', 'pcSave'].forEach(id => $(id).disabled = n === 0);
    document.querySelectorAll('.pchit').forEach(h => h.classList.toggle('filled', !!photos[h.dataset.k]));
    if (n) scheduleExport();
    $('pcHint').textContent = n === 0 ? '사진을 한 장만 넣어도 카드를 저장할 수 있어요.'
      : n < 3 ? `빈 칸이 ${3 - n}개 있어요. 그대로 저장하면 카드 무늬로 채워져요.` : '사진을 끌면 보이는 부분을 옮길 수 있어요.';
  }

  // 큰 사진은 줄여서 보관 (메모리·속도)
  function loadFile(file) {
    return new Promise((res, rej) => {
      const url = URL.createObjectURL(file); const img = new Image();
      img.onload = () => {
        const m = 1800 / Math.max(img.width, img.height);
        if (m >= 1) { res(img); return; }
        const c = document.createElement('canvas'); c.width = Math.round(img.width * m); c.height = Math.round(img.height * m);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(url);
        const out = new Image(); out.onload = () => res(out); out.src = c.toDataURL('image/jpeg', 0.92);
      };
      img.onerror = () => rej(new Error('사진을 열지 못했어요. 다른 사진을 골라 보세요.'));
      img.src = url;
    });
  }

  const pick = key => { target = key; $('pcFile').value = ''; $('pcFile').click(); };
  $('pcFile').addEventListener('change', async e => {
    const f = e.target.files && e.target.files[0]; if (!f || !target) return;
    try { photos[target] = { img: await loadFile(f), ox: 0.5, oy: 0.5 }; draw(false); }
    catch (err) { alert(err.message); }
  });
  document.querySelectorAll('#pcSlots button').forEach(b => b.onclick = () => pick(b.dataset.k));
  $('pcMemo').addEventListener('input', () => draw(false));
  $('pcDate').addEventListener('change', () => draw(false));
  $('pcMemo').addEventListener('change', () => draw(false));

  // 미리보기의 사진 칸: 빈 칸을 누르면 사진 고르기, 사진이 든 칸은 끌어서 위치 옮기기(그냥 누르면 바꾸기).
  // 칸 밖이나 빈 칸에서 위아래로 밀면 화면이 스크롤된다.
  const toCard = e => { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) * W / r.width, y: (e.clientY - r.top) * H / r.height }; };
  let drag = null;
  document.querySelectorAll('.pchit').forEach(el => {
    const s = SLOTS.find(x => x.key === el.dataset.k);
    el.addEventListener('pointerdown', e => {
      drag = { s, start: toCard(e), moved: false, p: photos[s.key], o: photos[s.key] && { ox: photos[s.key].ox, oy: photos[s.key].oy } };
      if (drag.p) el.setPointerCapture(e.pointerId);
    });
    el.addEventListener('pointermove', e => {
      if (!drag || !drag.p) return;
      const pt = toCard(e), dx = pt.x - drag.start.x, dy = pt.y - drag.start.y;
      if (Math.hypot(dx, dy) > 12) drag.moved = true;
      if (!drag.moved) return;
      const c = cover(drag.p.img, drag.s, 0, 0), ex = c.dw - drag.s.w, ey = c.dh - drag.s.h;
      drag.p.ox = ex > 0 ? Math.min(1, Math.max(0, drag.o.ox - dx / ex)) : 0.5;
      drag.p.oy = ey > 0 ? Math.min(1, Math.max(0, drag.o.oy - dy / ey)) : 0.5;
      draw(false); e.preventDefault();
    });
    el.addEventListener('pointerup', () => { if (drag && !drag.moved) pick(drag.s.key); drag = null; });
    el.addEventListener('pointercancel', () => { drag = null; });   // 빈 칸에서 스크롤로 바뀐 경우
  });

  // 저장·공유
  // 아이폰은 공유 창을 '버튼을 누른 그 순간'에만 열어 준다. 그래서 카드 이미지를 미리 만들어 두고, 누르면 바로 공유한다.
  let file = null, exportTimer = 0;
  const fileName = () => `caribbeanbay-photocard-${($('pcDate').value || today())}.jpg`;
  function scheduleExport() {
    clearTimeout(exportTimer);
    exportTimer = setTimeout(() => {
      if (!Object.keys(photos).length) { file = null; return; }
      draw(true);                                                  // 안내 문구 없는 저장용 그림
      cv.toBlob(b => { file = b && new File([b], fileName(), { type: 'image/jpeg' }); }, 'image/jpeg', 0.92);   // 그리는 순간의 그림을 가져감
      draw(false, true);
    }, 250);
  }
  const ua = navigator.userAgent;
  const IN_APP = /KAKAOTALK|Instagram|FBAN|FBAV|Line\/|NAVER|DaumApps|everytimeApp/i.test(ua);
  let toastTimer = 0;
  const toast = (msg, ms = 4500) => {
    const t = $('pcToast'); t.innerHTML = msg; t.hidden = false;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => t.hidden = true, ms);
  };
  const canShareFile = () => !!(file && navigator.canShare && navigator.canShare({ files: [file] }));
  function download() {
    const a = document.createElement('a'); a.href = URL.createObjectURL(file); a.download = fileName();
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  async function share(kind) {
    if (!file) { toast('카드를 만들고 있어요. 잠시 후 다시 눌러 보세요.', 2500); scheduleExport(); return; }
    const guide = {
      insta: '공유 창에서 <b>Instagram</b>을 고르면 스토리나 피드에 올릴 수 있어요. 안 보이면 오른쪽 끝 ‘더보기’를 눌러 보세요.',
      kakao: '공유 창에서 <b>카카오톡</b>을 고르고, 보낼 친구를 선택하면 돼요.',
      save: '공유 창에서 <b>이미지 저장</b>을 누르면 사진 앱에 저장돼요.',
    }[kind];
    if (canShareFile()) {
      toast(guide, 6000);
      try {
        await navigator.share({ files: [file], text: kind === 'save' ? undefined : '오늘 우리, 이렇게 놀았어. #캐리비안베이 #오늘의포토카드' });
        $('pcToast').hidden = true;
      } catch (e) {
        if (e && e.name === 'AbortError') { $('pcToast').hidden = true; return; }
        download(); toast('공유 창을 열지 못해서 이미지로 저장했어요. 사진 앱에서 골라 올려 보세요.');
      }
      return;
    }
    download();
    toast(IN_APP
      ? '이 앱에서는 바로 공유할 수 없어서 이미지로 저장했어요. 메뉴에서 ‘Safari로 열기’를 누르면 바로 공유할 수 있어요.'
      : kind === 'save' ? '카드를 이미지로 저장했어요. 다운로드 폴더나 앨범에서 확인해 보세요.'
      : `카드를 이미지로 저장했어요. ${kind === 'kakao' ? '카카오톡' : '인스타그램'}에서 이 이미지를 골라 올려 보세요.`, 7000);
  }
  $('pcInsta').onclick = () => share('insta');
  $('pcKakao').onclick = () => share('kakao');
  $('pcSave').onclick = () => share('save');

  // 글꼴이 준비된 뒤 다시 그리기 (처음엔 기본 글꼴로 그려질 수 있음)
  tpl.onload = () => draw(false);
  if (document.fonts) Promise.all(['700 57px "Noto Sans KR"', '500 38px "Noto Sans KR"'].map(f => document.fonts.load(f))).then(() => draw(false)).catch(() => {});
  window.__photocard = { draw, photos, SLOTS };
})();
