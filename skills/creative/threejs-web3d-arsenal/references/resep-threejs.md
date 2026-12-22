# Resep three.js one-file yang teruji (VPS tanpa GPU, SwiftShader)

Inti: satu kanvas 1280×720, three.min.js **vendored** (tanpa CDN, tanpa import map), layout
ber-seed (determinisme), objek berulang lewat InstancedMesh, tone mapping ACES, HUD sebagai HTML.
Contoh di bawah = halaman `/root/repo-killer/uji-threejs/index.html` yang menghasilkan
**18.728 warna unik, 182.758 B, fps 32,7, 23 objek, 18.240 segitiga, 0 pageerror** (r160, SwiftShader).

## 1. Kerangka (r150 pakai `outputEncoding`, r152+ pakai `outputColorSpace`)

```html
<script src="three.min.js"></script>
<script>
const W=1280,H=720;
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(W,H);
if ('outputColorSpace' in renderer) renderer.outputColorSpace = THREE.SRGBColorSpace; // r152+
else renderer.outputEncoding = THREE.sRGBEncoding;                                    // r150
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
window.__triScene = scene;              // diekspos supaya probe CDP bisa menghitung objek/segitiga
scene.background = new THREE.Color(0x0a0d14);
scene.fog = new THREE.Fog(0x0a0d14, 22, 60);
const cam = new THREE.PerspectiveCamera(38, W/H, 0.1, 200);
cam.position.set(0,7,17); cam.lookAt(0,2.2,0);
scene.add(new THREE.AmbientLight(0xffffff, 0.5));
const d1=new THREE.DirectionalLight(0xffffff,2.1); d1.position.set(6,12,8); scene.add(d1);
const d2=new THREE.DirectionalLight(0x4f8cff,1.2); d2.position.set(-8,5,-6); scene.add(d2);
</script>
```

## 2. RNG ber-seed (mulberry32) + tata letak deterministik

```js
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);
  t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const R = mulberry32(1337);
```

## 3. Banyak objek = InstancedMesh (1 draw call)

```js
const tileGeo = new THREE.BoxGeometry(1.9,0.25,1.9);
const tileMat = new THREE.MeshStandardMaterial({roughness:0.75, metalness:0.05});
const N=18, tiles=new THREE.InstancedMesh(tileGeo, tileMat, N*N);
const m=new THREE.Matrix4(); let k=0;
for(let x=0;x<N;x++)for(let z=0;z<N;z++){
  m.makeTranslation((x-N/2)*2, 0, (z-N/2)*2);
  tiles.setMatrixAt(k, m);
  const t=R(); tiles.setColorAt(k, new THREE.Color().setHSL(0.52+0.14*t,0.55,0.14+0.14*t));
  k++;
}
tiles.instanceMatrix.needsUpdate=true; scene.add(tiles);
```

## 4. Loop render + HUD HTML

```js
let t0=performance.now();
function frame(now){
  const dt=Math.min(0.05,(now-t0)/1000); t0=now;
  grup.rotation.y += dt*0.55;
  renderer.render(scene,cam);
  document.getElementById('hud').textContent='three.js '+THREE.REVISION+' · berjalan';
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
```

## 5. Sajikan + buktikan (perintah teruji)

```bash
cd folder && python3 -m http.server 8791 --bind 127.0.0.1 &
curl -s http://127.0.0.1:8791/index.html | grep -c "Uji three.js"        # ≥1 = benar halaman kita
CDP_PORT=9333 /root/hermes3d/venv/bin/python /root/hermes3d/cdp_shot.py http://127.0.0.1:8791/index.html shot.png 12
CDP_PORT=9711 /root/hermes3d/venv/bin/python /root/hermes3d/cdp_konsol.py http://127.0.0.1:8791/index.html 8
```

## 6. Probe fps + jumlah objek/segitiga lewat CDP (skrip `/root/repo-killer/uji-threejs/probe.py`)

Menavigasi halaman, lalu `Runtime.evaluate` dengan `awaitPromise:true` menjalankan:

```js
(async () => {
  let c=0; const t0=performance.now();
  await new Promise(res=>{function tick(){c++;if(performance.now()-t0<2000)requestAnimationFrame(tick);else res();}requestAnimationFrame(tick);});
  const fps=c/((performance.now()-t0)/1000);
  let o=0,tr=0; window.__triScene.traverse(x=>{o++; if(x.geometry){const g=x.geometry;
    const cnt=x.isInstancedMesh?x.count:1;
    if(g.index) tr+=g.index.count/3*cnt; else if(g.attributes.position) tr+=g.attributes.position.count/3*cnt;}});
  return JSON.stringify({fps:Math.round(fps*10)/10, objs:o, tris:Math.round(tr), rev:THREE.REVISION});
})()
```

Hasil terukur di VPS ini: `{fps:32.7, canvases:1, w:1280, h:720, objs:23, tris:18240, rev:"160"}`;
contoh shader isometrik berat (`anatomy/ripple-tank`) hanya **fps 2,5** (2 kanvas 712×722) — anggarkan itu.

## 7. Ukur warna + gelap dari PNG hasil CDP

```python
from PIL import Image
im=Image.open('shot.png').convert('RGB')
c=im.getcolors(10**7); px=list(im.getdata()); n=len(px)
print('uniq',len(c),'gelap%',round(100*sum(1 for r,g,b in px if r+g+b<45)/n,2))
```

Kanvas kosong ≈ 2.000 warna; frame nyata > 8.000. Persen gelap bergantung latar (scene latar gelap
memang gelap by design) — yang penting **warna unik tinggi + objek terlihat saat dibuka (vision)**.
