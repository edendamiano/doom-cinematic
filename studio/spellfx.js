/* Transparent effects for gestures and timer completion on the 576 × 624 stage. Animation is sampled
 * from the caller's clock, so pausing and seeking leave no particle state.
 */
function createSpellFX(canvas) {
 const ctx = canvas.getContext('2d', {alpha: true});
 if (!ctx) return {draw() {}, clear() {}};

 const width = 576, height = 624, tau = Math.PI * 2;
 const chestX = 288, chestY = 273;
 const colors = {
  jade: {edge: '#7af5b7', core: '#ecffba', accent: '#e5c482'},
  storm: {edge: '#8acaff', core: '#e3f5ff', accent: '#b2a2ff'},
  sun: {edge: '#ffbf61', core: '#fff2c6', accent: '#ffe0a1'},
  void: {edge: '#cf9fff', core: '#eee3ff', accent: '#ffc1bc'}
 };
 let painted = false;
 const halos = new Map();

 const clamp = x => Math.max(0, Math.min(1, x));
 const ease = x => clamp(x) ** 2 * (3 - 2 * clamp(x));
 const out = x => 1 - (1 - clamp(x)) ** 3;
 const seed = (i, offset = 0) => {
  const n = Math.sin(i * 159.471 + offset * .313 + 31) * 41351.827;
  return n - Math.floor(n);
 };
 const palette = kind => colors[kind] ?? colors.jade;

 function ink(color, alpha) {
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.globalAlpha = clamp(alpha);
 }
 function stroke(color, alpha, lineWidth) {
  ink(color, alpha);
  ctx.lineWidth = lineWidth;
  ctx.stroke();
 }
 function fill(color, alpha) {
  ink(color, alpha);
  ctx.fill();
 }
 function arc(x, y, r, a, b, color, alpha, lineWidth) {
  if (r <= 0 || alpha <= 0 || b <= a) return;
  ctx.beginPath();
  ctx.arc(x, y, r, a, b);
  stroke(color, alpha, lineWidth);
 }
 function line(x, y, ex, ey, color, alpha, lineWidth) {
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(ex, ey);
  stroke(color, alpha, lineWidth);
 }
 function facet(x, y, r, tilt, c, alpha) {
  if (r < .25 || alpha <= 0) return;
  const u = Math.cos(tilt) * r, v = Math.sin(tilt) * r;
  ctx.beginPath();
  ctx.moveTo(x + u, y + v);
  ctx.lineTo(x + v * .52, y - u * .52);
  ctx.lineTo(x - u, y - v);
  ctx.lineTo(x - v * .52, y + u * .52);
  ctx.closePath();
  fill(c, alpha);
 }
 function halo(x, y, radius, color, alpha) {
  if (radius <= 0 || alpha <= 0) return;
  if (!halos.has(color)) {
   const tile = canvas.ownerDocument.createElement('canvas');
   tile.width = tile.height = 100;
   const brush = tile.getContext('2d');
   const mist = brush.createRadialGradient(50, 50, 0, 50, 50, 50);
   mist.addColorStop(0, color + 'd9');
   mist.addColorStop(.22, color + '77');
   mist.addColorStop(.58, color + '25');
   mist.addColorStop(1, color + '00');
   brush.fillStyle = mist;
   brush.fillRect(0, 0, 100, 100);
   halos.set(color, tile);
  }
  ctx.globalAlpha = clamp(alpha);
  ctx.drawImage(halos.get(color), x - radius, y - radius, radius * 2, radius * 2);
 }

 function beamRing(x, y, radius, tilt, phase, c, opacity, wide = 2.9) {
  const squash = Math.max(.1, tilt);
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(1, squash);
  for (let i = 0; i < 4; i++) {
   const a = phase + i * tau / 4;
   const b = a + 1.1;
   arc(0, 0, radius, a, b, c.edge, opacity * .25, wide * 3.1);
   arc(0, 0, radius, a, b, c.core, opacity * .89, wide);
   arc(0, 0, radius * .91, a - .08, b - .45, c.accent, opacity * .62, wide * .66);
   facet(radius * Math.cos(b), radius * Math.sin(b), 6, b + .75, c.core, opacity);
  }
  ctx.restore();
 }

 const cubic = (x, a, b, c, d) => (1-x)**3*a + 3*(1-x)**2*x*b + 3*(1-x)*x*x*c + x*x*x*d;
 function converge(x, y, age, c, reduce) {
  if (age >= 815) return;
  const t = age / 630, fracture = 1 - ease(age / 215);
  if (fracture > 0) {
   halo(x, y, 61, c.edge, fracture * .5);
   arc(x, y, reduce ? 25 : 20 + 37 * out(t), 0, tau, c.core, fracture * .85, 3);
  }
  if (reduce) return;
  for (let i = 0; i < 13; i++) {
   const p = clamp((age - i * 8) / (420 + 85 * seed(i, y)));
   if (!p || p === 1) continue;
   const f = p ** 1.12, tail = Math.max(0, f - .095);
   const a = i * 2.395 + x * .007, curve = 71 + seed(i) * 34;
   const sx = x + Math.cos(a) * curve, sy = Math.min(590, y + Math.sin(a) * curve);
   const mx = chestX + Math.sin(a) * 122, my = chestY + 47 + Math.cos(a) * 41;
   const dx = cubic(f, x, sx, mx, chestX), dy = cubic(f, y, sy, my, chestY);
   const ex = cubic(tail, x, sx, mx, chestX), ey = cubic(tail, y, sy, my, chestY);
   const alpha = .91 * (1 - ease((p - .76) / .24));
   line(ex, ey, dx, dy, i % 3 ? c.edge : c.accent, alpha * .65, i % 3 ? 2.2 : 4);
   facet(dx, dy, (4.6 + 3.4 * seed(i)) * (1 - p * .52), a + f, c.core, alpha);
  }
  const pulse = (age - 340) / 475;
  if (pulse > 0 && pulse < 1) {
   const alpha = Math.sin(Math.PI * pulse) * (1 - pulse * .45);
   const radius = 20 + 75 * out(pulse);
   halo(chestX, chestY, radius * 1.14, c.edge, alpha * .49);
   beamRing(chestX, chestY, radius, .53, pulse * 1.5, c, alpha, 2.42);
  }
 }

 function flash(type, x, y, age, c, reduce) {
  const t = clamp(age / (type === 'pet' ? 690 : 830));
  const progress = reduce ? .2 : out(t);
  const alpha = (1 - t) ** 1.6;
  const pet = type === 'pet';
  const nearFace = x > 217 && x < 359 && y < 211;
  const centerY = nearFace ? chestY - 26 : y;
  const radius = (pet ? 21 : 30) + progress * (pet ? 27 : 63);
  halo(x, centerY, radius * 1.3, c.edge, alpha * (pet ? .31 : .5));
  if (reduce) return;
  if (!pet) beamRing(x, centerY, radius, .59, t * 2.8, c, alpha * .81, 2.8);
  for (let i = 0; i < (pet ? 7 : 12); i++) {
   const angle = i * 2.4 + .25 * t;
   const d = radius + 12 * seed(i, x);
   const px = x + Math.cos(angle) * d, py = centerY + Math.sin(angle) * d * .6 - 23 * progress;
   facet(px, py, 2.9 + 3.5 * seed(i, y), angle + .8, i % 2 ? c.edge : c.core, alpha);
  }
 }

 function seal(type, age, c, reduce) {
  const crown = type === 'crown';
  const t = clamp(age / (crown ? 1500 : 1130));
  const life = Math.min(1, age / 145) * (1 - ease((t - .29) / .71));
  const delay = .28 + t * .83;
  const progress = reduce ? .56 : out(t);
  const radius = 69 + progress * (crown ? 131 : 107);
  const centerY = crown ? 345 : 379;
  halo(chestX, centerY, radius * .94, c.edge, life * .28);
  if (reduce) {
   arc(chestX, centerY, radius * .66, .24, Math.PI - .24, c.core, life * .68, 4.8);
   return;
  }
  beamRing(chestX, centerY + 123, radius, .31, t * 2.25, c, life, crown ? 4.5 : 3.8);
  beamRing(chestX, centerY + 48, radius * .79, .4, -t * 2.6 + 2, c, life * .74);
  if (crown) {
   // Twin fan-shaped rays wrap around the shoulders with a clear center.
   for (const side of [-1, 1]) {
    for (let i = 0; i < 8; i++) {
     const f = i / 7;
     const bend = .65 + f * 1.85;
     const reach = radius * (.81 + .28 * f);
     const x0 = chestX + side * 59, y0 = centerY + 35 + f * 50;
     const x1 = chestX + side * (54 + reach * Math.sin(bend)), y1 = centerY + (i - 4) * reach * .32;
     const x2 = chestX + side * (77 + reach * (.49 + f * .44)), y2 = 108 + 35 * f + 96 * delay;
     ctx.beginPath();
     ctx.moveTo(x0, y0);
     ctx.quadraticCurveTo(x1, y1, x2, y2);
     stroke(c.edge, life * .19, 9 - f * 3);
     stroke(c.core, life * (.72 - f * .3), 2.8 - f);
     facet(x2, y2, 8 - f * 4, 1.42, c.core, life);
    }
   }
  }
  const sparkCount = crown ? 26 : 17;
  for (let i = 0; i < sparkCount; i++) {
   const a = i * 2.395 - t * .7;
   const r = radius * (.48 + .79 * seed(i));
   const y = centerY + Math.sin(a) * r * .55 + 113 * seed(i, 6) - progress * 57;
   const x = chestX + Math.cos(a) * r;
   const pulse = .45 + .55 * Math.sin(i * 1.76 + t * 7.1) ** 2;
   facet(x, y, (3 + 6 * seed(i, 26)) * pulse, a + t, i % 4 ? c.core : c.edge, life * pulse);
  }
 }

 function clear() {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  painted = false;
 }
 function draw({bursts = [], reduce = false} = {}) {
  if (painted) clear();
  if (!bursts.length) return;
  ctx.save();
  ctx.scale(canvas.width / width, canvas.height / height);
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  for (const {x = chestX, y = chestY, age, kind, type} of bursts) {
   if (age < 0 || age > 1500) continue;
   const c = palette(type === 'crown' ? 'sun' : kind);
   switch (type) {
    case 'hit': converge(x, y, age, c, reduce); break;
    case 'combo':
    case 'crown': seal(type, age, c, reduce); break;
    case 'cast':
    case 'pet': flash(type, x, y, age, c, reduce); break;
   }
  }
  ctx.restore();
  painted = true;
 }

 return {draw, clear};
}
