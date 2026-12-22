# GSAP animation recipes (verified)

Distilled from `greensock/gsap-skills` (`skills/gsap-*/SKILL.md`, `skills/llms.txt`, `examples/vanilla`).
Library version in the wild: **gsap 3.15.1** (npm `latest`). GSAP and **all** plugins are free since
Webflow's acquisition — install everything from the public `gsap` package, no Club token / `.npmrc`.

## Loading (pick one)
- **Page (simplest, verified):** classic script → global `gsap`.
  `<script src="https://unpkg.com/gsap@3.15.1/dist/gsap.min.js"></script>`
- **Module/bundler:** `import { gsap } from "gsap";` then `import { ScrollTrigger } from "gsap/ScrollTrigger";`
  `gsap.registerPlugin(ScrollTrigger);` (register once per app).
- Avoid importing the CDN root `index.js` as a module in a plain page — it is a thin re-export; use the dist build.

## Core rules
1. **Prefer transform aliases** `x/y/rotation/scale` over `left/top/width` (compositor, no layout).
2. Use **`autoAlpha`** instead of `opacity` — it also toggles `visibility` and avoids invisible-but-clickable elements.
3. **Sequence with a timeline**, not chained `delay`. Use the **position parameter** (`"+=0.2"`, `"-=0.1"`, `"<"`, labels).
4. **ScrollTrigger goes on the timeline**, not on a child tween. Call `ScrollTrigger.refresh()` after DOM/layout changes.
5. **React:** `useGSAP()` from `@gsap/react` with a `scope` ref (no bare selectors), and let it auto-cleanup; or
   `gsap.context(() => {…}, scope)` in `useEffect` with `ctx.revert()` on unmount. SSR: create tweens in effects only.
6. **Vue/Svelte:** create in `onMounted`/`useEffect`-equivalent, kill tweens + `ScrollTrigger.kill()` on unmount; scope selectors.

## Canonical vanilla pattern (from `examples/vanilla/main.js`)
```js
gsap.registerPlugin(ScrollTrigger);

// single tween — transform + autoAlpha
gsap.to("#single", { x: 120, autoAlpha: 1, duration: 0.6, ease: "power2" });

// timeline — sequencing with position params
const tl = gsap.timeline({ defaults: { duration: 0.5, ease: "power2" } });
tl.to(".a", { x: 100 })
  .to(".b", { y: 40 }, "+=0.2")
  .to(".c", { autoAlpha: 0 }, "-=0.1");

// ScrollTrigger on the timeline (scrub)
const tl2 = gsap.timeline({
  scrollTrigger: { trigger: "#scroll-section", start: "top center", end: "bottom center", scrub: true }
});
tl2.to(".panel", { x: 100 }).to(".panel", { rotation: 5, duration: 0.7 });
// after layout changes: ScrollTrigger.refresh();
```

## Deterministic proof frame (used by this skill's test)
```js
const tl = gsap.timeline({ paused: true, defaults: { ease: "power3.out", duration: 1 } });
gsap.utils.toArray(".box").forEach((b, i) =>
  tl.fromTo(b, { scale: 0.6 }, { x: 200 - i*80, rotation: i*6, scale: 1, duration: 1.2 }, i * 0.08));
tl.progress(0.5);            // freeze a reproducible frame for the screenshot
```
Measured in the probe page: `gsap.version = 3.15.1`, 6 animated elements, `tl.duration() = 1.60 s`,
screenshot 1280×577 / 68,953 B / 1,964 unique colors.

## Motion quality borrowed from motionmaxxing's corpus
- Median move **10 f (0.33 s)**; land **decelerates** (`power3.out`), leave **accelerates** (`power2.in`).
- Overshoot **< 9%**; **nothing grows from zero** (arrive from oversize, e.g. 3.5×). Prefer `M.ease.softLand` /
  `snapSettle` style curves if using motionmaxxing's `runtime/motion.js`.
- Prefer **transforms over opacity fades**; **cut on motion**.
- utilities: `gsap.utils.{clamp,mapRange,normalize,interpolate,random,snap,toArray,wrap,pipe}`.
