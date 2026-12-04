// 포스터 PNG들로 MindAR 인식 파일(.mind)을 만든다. 순서가 곧 사이트의 targetIndex (FLOAT 0, RUSH 1, WAVE 2).
// usage: node compile.mjs float.png rush.png wave.png out.mind
// (설치할 때: npm install --ignore-scripts  ← mind-ar의 canvas 빌드를 건너뛴다)
import fs from 'fs';
import { PNG } from 'pngjs';
import * as tf from '@tensorflow/tfjs';
import { CompilerBase } from 'mind-ar/src/image-target/compiler-base.js';
import { extractTrackingFeatures } from 'mind-ar/src/image-target/tracker/extract-utils.js';
import { buildTrackingImageList } from 'mind-ar/src/image-target/image-list.js';
import 'mind-ar/src/image-target/detector/kernels/cpu/index.js';

class NodeCompiler extends CompilerBase {
  createProcessCanvas(img) {          // 브라우저 canvas 대신 PNG 픽셀을 그대로 넘긴다
    return { getContext: () => ({ drawImage() {}, getImageData: () => ({ data: img.data }) }) };
  }
  compileTrack({ targetImages }) {
    return Promise.resolve(targetImages.map(t => extractTrackingFeatures(buildTrackingImageList(t), () => {})));
  }
}

const args = process.argv.slice(2);
const outPath = args.pop();
if (!args.length) { console.error('usage: node compile.mjs a.png b.png ... out.mind'); process.exit(1); }
await tf.setBackend('cpu');
const imgs = args.map(p => {
  let png = PNG.sync.read(fs.readFileSync(p));
  // 인식 속도를 위해 긴 변을 842px 정도로 줄인다 (A4 포스터 1190x1684 → 595x842)
  const k = Math.max(1, Math.round(Math.max(png.width, png.height) / 842));
  if (k > 1) {
    const w = Math.floor(png.width / k), h = Math.floor(png.height / k), out = new PNG({ width: w, height: h });
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 4; c++) {
      let s = 0; for (let dy = 0; dy < k; dy++) for (let dx = 0; dx < k; dx++) s += png.data[((y * k + dy) * png.width + (x * k + dx)) * 4 + c];
      out.data[(y * w + x) * 4 + c] = s / (k * k);
    }
    png = out;
  }
  return { width: png.width, height: png.height, data: png.data };
});
const c = new NodeCompiler();
let last = -10;
await c.compileImageTargets(imgs, p => { if (p - last >= 20) { last = p; console.log('진행', p.toFixed(0) + '%'); } });
fs.writeFileSync(outPath, Buffer.from(c.exportData()));
console.log('저장', outPath, fs.statSync(outPath).size, 'bytes');
