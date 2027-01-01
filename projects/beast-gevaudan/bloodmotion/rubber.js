/* Rubber-hose ink cartoon kit for bloodmotion (canvas 2D, deterministic).
   @dark-history-mysteries — Beast of Gévaudan, 1930s ink-on-parchment look.
   No external assets, no Math.random, no Date.now: every frame is a function of t. */
'use strict';

var P = {
  ink: '#241d16', ink2: '#3d3127', paper: '#f4ecda', paperDk: '#e2d5b4',
  cream: '#fbf4e2', skin: '#f2c894', skinSh: '#d6a670',
  robe: '#6b4a2f', robeSh: '#503521', hood: '#543b24',
  wood: '#7a5230', woodDk: '#5c3c23', woodLt: '#926642',
  navy: '#161c30', navy2: '#0a0e1c', wall: '#384454', wall2: '#222a36',
  gold: '#d9a94f', goldLt: '#f0cd7e', goldDk: '#966e2c',
  rust: '#b0512f', rustLt: '#d46c44', red: '#c03b2a',
  teal: '#2e4a4f', tealDk: '#20363a', stone: '#566070', stoneDk: '#3e4858',
  ice: '#9fb4c4', beast: '#7b6a5a', beastSh: '#5a4b3f', beastLt: '#9c8a77',
  blood: '#8e2b24', white: '#faf6eb', mist: '#cfc6b0'
};

function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function s01(v) { return clamp(v, 0, 1); }
function seg(t, a, b) { return b > a ? s01((t - a) / (b - a)) : (t >= b ? 1 : 0); }
function lerp(a, b, p) { return a + (b - a) * p; }
function easeOut(p) { p = s01(p); return 1 - Math.pow(1 - p, 3); }
function easeIn(p) { p = s01(p); return p * p * p; }
function easeBack(p) { p = s01(p); var c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); }
function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453123; return x - Math.floor(x); }
function rng(seed) {
  var a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    var t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function wob(t, f, ph, amp) { return Math.sin(t * (f || 2) + (ph || 0)) * (amp === undefined ? 1 : amp); }

function stroke(ctx, w, col) {
  ctx.strokeStyle = col || P.ink;
  ctx.lineWidth = w === undefined ? 6 : w;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
}
function fs(ctx, fill, w, col) {
  ctx.fillStyle = fill;
  ctx.fill();
  if (w !== 0) { stroke(ctx, w === undefined ? 6 : w, col); ctx.stroke(); }
}
function ell(ctx, x, y, rx, ry, rot, fill, w, col) {
  ctx.beginPath();
  ctx.ellipse(x, y, Math.max(0.2, rx), Math.max(0.2, ry), rot || 0, 0, Math.PI * 2);
  fs(ctx, fill, w, col);
}
function rr(ctx, x, y, w, h, r, fill, sw, col) {
  r = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
  fs(ctx, fill, sw, col);
}
function line(ctx, x1, y1, x2, y2, w, col) {
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); stroke(ctx, w, col); ctx.stroke();
}
function qline(ctx, x0, y0, cx, cy, x1, y1, w, col) {
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(cx, cy, x1, y1); stroke(ctx, w, col); ctx.stroke();
}
function poly(ctx, pts, fill, w, col) {
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
  for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.closePath(); fs(ctx, fill, w, col);
}
function star(ctx, x, y, r, n, rot, fill, w) {
  ctx.beginPath();
  for (var i = 0; i < n * 2; i++) {
    var a = rot + i * Math.PI / n, rad = i % 2 ? r * 0.42 : r;
    var px = x + Math.cos(a) * rad, py = y + Math.sin(a) * rad;
    if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }
  ctx.closePath(); fs(ctx, fill, w, P.ink);
}
function text(ctx, str, x, y, size, col, fontName, align, weight, outline) {
  ctx.save();
  ctx.font = (weight || 700) + ' ' + size + 'px ' + (fontName || '"Playfair Display", Georgia, serif');
  ctx.textAlign = align || 'left';
  ctx.textBaseline = 'alphabetic';
  TEXT_OUTLINE = outline || 0;
  ctx.fillStyle = col || P.ink;
  ctx.fillText(str, x, y);
  TEXT_OUTLINE = 0;
  ctx.restore();
}
function wrapText(ctx, str, maxW, size, fontName, weight) {
  // bloodmotion's canvas 2D does not rasterise text (and measureText is unreliable);
  // use a deterministic average-glyph-width estimate, then render through DOM text.
  var fam = fontName || '"Inter", sans-serif';
  var f = /mono/i.test(fam) ? 0.61 : (/serif/i.test(fam) ? 0.55 : 0.56);
  var words = String(str).split(/\s+/), lines = [], cur = '';
  for (var i = 0; i < words.length; i++) {
    var test = cur ? cur + ' ' + words[i] : words[i];
    if (test.length * size * f > maxW && cur) { lines.push(cur); cur = words[i]; }
    else cur = test;
  }
  if (cur) lines.push(cur);
  return lines;
}

/* ---------------------- DOM text projector for canvas ----------------------
   bloodmotion draws canvas shapes but not canvas fillText, so every text() call
   is collected with the current 2D transform and flushed into pooled DOM nodes. */
var TX = {a: 1, b: 0, c: 0, d: 1, e: 0, f: 0};
var TXS = [];
var TEXT_ITEMS = [];
var TEXT_OUTLINE = 0;
var TEXT_ROOT = null;
var TEXT_POOL = [];

function mmul(m, n) {
  return {a: m.a * n.a + m.c * n.b, b: m.b * n.a + m.d * n.b,
          c: m.a * n.c + m.c * n.d, d: m.b * n.c + m.d * n.d,
          e: m.a * n.e + m.c * n.f + m.e, f: m.b * n.e + m.d * n.f + m.f};
}
function installTextLayer(ctx, root) {
  TEXT_ROOT = root;
  TEXT_POOL = Array.prototype.slice.call(root.querySelectorAll('.t'));
  var o = {
    save: ctx.save.bind(ctx), restore: ctx.restore.bind(ctx),
    translate: ctx.translate.bind(ctx), scale: ctx.scale.bind(ctx),
    rotate: ctx.rotate.bind(ctx), fillText: ctx.fillText.bind(ctx),
    strokeText: ctx.strokeText.bind(ctx)
  };
  ctx.save = function () { o.save(); TXS.push({a: TX.a, b: TX.b, c: TX.c, d: TX.d, e: TX.e, f: TX.f}); };
  ctx.restore = function () { o.restore(); if (TXS.length) TX = TXS.pop(); };
  ctx.translate = function (x, y) { o.translate(x, y); TX = mmul(TX, {a: 1, b: 0, c: 0, d: 1, e: x, f: y}); };
  ctx.scale = function (x, y) { o.scale(x, y); TX = mmul(TX, {a: x, b: 0, c: 0, d: y, e: 0, f: 0}); };
  ctx.rotate = function (r) {
    o.rotate(r);
    TX = mmul(TX, {a: Math.cos(r), b: Math.sin(r), c: -Math.sin(r), d: Math.cos(r), e: 0, f: 0});
  };
  ctx.fillText = function (s, x, y) { pushText(s, x, y, this, false); };
  ctx.strokeText = function () { /* outline is drawn as text-shadow on fillText */ };
}
function beginText() { TEXT_ITEMS = []; TX = {a: 1, b: 0, c: 0, d: 1, e: 0, f: 0}; TXS = []; }
function pushText(str, x, y, ctx, stroke) {
  if (!TEXT_ROOT || str === '' || str === null || str === undefined) return;
  var m = /(\d+(?:\.\d+)?)px\s+(.+)$/.exec(ctx.font || '700 40px "Inter", sans-serif');
  var size = m ? parseFloat(m[1]) : 40;
  var rest = m ? m[2] : '"Inter", sans-serif';
  var weight = /^(\d+|bold|normal)/i.exec(rest);
  var fam = weight ? rest.slice(weight[0].length).trim() : rest;
  var px = TX.a * x + TX.c * y + TX.e;
  var py = TX.b * x + TX.d * y + TX.f;
  var sc = Math.hypot(TX.a, TX.b) || 1;
  var ang = Math.atan2(TX.b, TX.a);
  var col = stroke ? ctx.strokeStyle : ctx.fillStyle;
  var al = ctx.textAlign === 'center' ? 0.5 : (ctx.textAlign === 'right' ? 1 : 0);
  TEXT_ITEMS.push({s: String(str), x: px, y: py, size: size * sc, weight: weight ? weight[0] : 700,
                   fam: fam, col: col, align: al, ang: ang, ol: TEXT_OUTLINE * sc});
}
function flushText() {
  if (!TEXT_ROOT) return;
  for (var i = 0; i < TEXT_POOL.length; i++) {
    var el = TEXT_POOL[i], it = TEXT_ITEMS[i];
    if (!it) { el.style.display = 'none'; continue; }
    el.style.display = 'block';
    el.textContent = it.s;
    el.style.font = it.weight + ' ' + it.size.toFixed(1) + 'px ' + it.fam;
    el.style.color = it.col;
    el.style.textAlign = it.align === 0.5 ? 'center' : (it.align === 1 ? 'right' : 'left');
    var offX = -it.align * 100, offY = -92;
    el.style.transformOrigin = '0 0';
    el.style.transform = 'translate(' + offX + '%,' + offY + '%) rotate(' + it.ang.toFixed(4) + 'rad)';
    el.style.left = it.x.toFixed(2) + 'px';
    el.style.top = it.y.toFixed(2) + 'px';
    if (it.ol > 0) {
      var lw = Math.max(1, it.ol * 0.45).toFixed(1);
      el.style.textShadow = lw + 'px 0 ' + P.ink + ',' + (-lw) + 'px 0 ' + P.ink + ',0 ' + lw + 'px ' + P.ink + ',0 ' + (-lw) + 'px ' + P.ink;
    } else el.style.textShadow = 'none';
  }
}

/* ------------------------------- stage / paper ------------------------------- */
function paperBg(ctx, W, H, t, night) {
  ctx.fillStyle = night ? P.navy : P.paper;
  ctx.fillRect(0, 0, W, H);
  var r = rng(1764);
  ctx.save();
  ctx.globalAlpha = night ? 0.07 : 0.09;
  for (var i = 0; i < 220; i++) {
    var x = r() * W, y = r() * H, s = 1 + r() * 2.5;
    ctx.fillStyle = night ? P.ice : P.robe;
    ctx.fillRect(x, y, s, s);
  }
  ctx.restore();
  // faint concentric ink rays from centre
  ctx.save();
  ctx.translate(W / 2, H * 0.45);
  ctx.globalAlpha = night ? 0.05 : 0.055;
  ctx.fillStyle = night ? P.ice : P.goldDk;
  for (var k = 0; k < 18; k++) {
    ctx.save(); ctx.rotate(k * Math.PI / 9 + wob(t, 0.12, 0, 0.03));
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-70, -H); ctx.lineTo(70, -H); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  ctx.restore();
}
function vignette(ctx, W, H, strength) {
  var g = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.28, W / 2, H / 2, Math.max(W, H) * 0.76);
  g.addColorStop(0, 'rgba(0,0,0,0)');
  g.addColorStop(1, 'rgba(20,14,8,' + (strength || 0.42) + ')');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
function filmBorders(ctx, W, H, t) {
  ctx.save();
  ctx.fillStyle = 'rgba(36,29,22,0.85)';
  var j = wob(t, 3.1, 0, 1.2);
  ctx.fillRect(0, 0, W, 12 + j);
  ctx.fillRect(0, H - 12 - j, W, 14 + j);
  ctx.restore();
}
function headerBug(ctx, W, t) {
  var x = W > 1200 ? 54 : 38, y = W > 1200 ? 46 : 60;
  rr(ctx, x, y, W > 1200 ? 470 : 390, 56, 10, 'rgba(22,28,48,0.88)', 3, P.gold);
  text(ctx, '@DARK HISTORY MYSTERIES', x + 18, y + 37, W > 1200 ? 24 : 20, P.goldLt, '"IBM Plex Mono", monospace', 'left', 700);
}
function cornerDate(ctx, W, y, label, col) {
  text(ctx, label, W - 54, y, 24, col || P.goldDk, '"IBM Plex Mono", monospace', 'right', 600);
}
function captionBar(ctx, W, H, str, big) {
  var box = document.getElementById('caption');
  if (!box) return;
  if (!str) { box.style.display = 'none'; return; }
  box.style.display = 'block';
  box.style.fontSize = (big || 44) + 'px';
  box.textContent = str;
}

/* ------------------------------- body parts ------------------------------- */
function glove(ctx, x, y, ang, sc, col) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang || 0); ctx.scale(sc || 1, sc || 1);
  ell(ctx, 0, 0, 22, 18, 0, col || P.white, 5, P.ink);
  ell(ctx, 16, -13, 8, 15, -0.35, col || P.white, 4, P.ink);
  ell(ctx, 24, -3, 8, 14, 0.05, col || P.white, 4, P.ink);
  ell(ctx, 22, 9, 8, 12, 0.45, col || P.white, 4, P.ink);
  line(ctx, -20, 4, -8, 6, 4, P.ink);
  ctx.restore();
}
function pieEye(ctx, x, y, r, lookX, lookY, wide) {
  ell(ctx, x, y, r, r * (wide ? 1.32 : 1.05), 0, P.white, 4.5, P.ink);
  var px = x + clamp(lookX || 0, -1, 1) * r * 0.38;
  var py = y + clamp(lookY || 0, -1, 1) * r * 0.32;
  ctx.beginPath();
  ctx.moveTo(px, py);
  ctx.lineTo(px + r * 0.62, py - r * 0.18);
  ctx.lineTo(px + r * 0.62, py + r * 0.18);
  ctx.closePath(); ctx.fillStyle = P.ink; ctx.fill();
}
function hoseLeg(ctx, x0, y0, cx, cy, x1, y1, w, col, footDir) {
  qline(ctx, x0, y0, cx, cy, x1, y1, w, P.ink);
  qline(ctx, x0, y0, cx, cy, x1, y1, w * 0.66, col);
  ell(ctx, x1 + (footDir || 1) * 14, y1 + 5, 34, 14, 0, P.ink, 4, P.ink);
  ell(ctx, x1 + (footDir || 1) * 12, y1 + 2, 28, 10, 0, P.robeSh, 3, P.ink);
}
function hoseArm(ctx, x0, y0, cx, cy, x1, y1, w, col, ga) {
  qline(ctx, x0, y0, cx, cy, x1, y1, w, P.ink);
  qline(ctx, x0, y0, cx, cy, x1, y1, w * 0.62, col);
  glove(ctx, x1, y1, ga || 0, 0.85);
}
function sweatDrop(ctx, x, y, sc) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc || 1, sc || 1);
  ctx.beginPath(); ctx.moveTo(0, -18); ctx.quadraticCurveTo(14, 4, 8, 12);
  ctx.quadraticCurveTo(0, 22, -8, 12); ctx.quadraticCurveTo(-14, 4, 0, -18); ctx.closePath();
  fs(ctx, P.ice, 3, P.ink);
  ctx.restore();
}
function questionMark(ctx, x, y, sc, rot, col) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0); ctx.scale(sc || 1, sc || 1);
  text(ctx, '?', 0, 0, 110, col || P.goldLt, '"Playfair Display", serif', 'center', 900, 8);
  ctx.restore();
}
function sparkle(ctx, x, y, r, t, col) {
  var sc = 0.7 + 0.35 * wob(t, 5, x * 0.01, 1);
  star(ctx, x, y, r * sc, 4, t * 0.6, col || P.goldLt, 3);
}
function speedLines(ctx, W, H, t, col) {
  var r = rng(77);
  ctx.save(); ctx.globalAlpha = 0.24; stroke(ctx, 4, col || P.ink);
  for (var i = 0; i < 16; i++) {
    var y = r() * H, x = ((r() * W + t * 520) % (W + 400)) - 200;
    line(ctx, x, y, x + 120 + r() * 220, y, 3 + r() * 4, col || P.ink);
  }
  ctx.restore();
}
function starburst(ctx, x, y, r, t, n) {
  var k = n || 16;
  ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.35);
  for (var i = 0; i < k; i++) {
    var a = i * Math.PI * 2 / k;
    poly(ctx, [[Math.cos(a) * r * 0.3, Math.sin(a) * r * 0.3],
               [Math.cos(a - 0.06) * r, Math.sin(a - 0.06) * r],
               [Math.cos(a + 0.06) * r, Math.sin(a + 0.06) * r]], i % 2 ? P.goldLt : P.gold, 3, P.ink);
  }
  ctx.restore();
}
function speechBubble(ctx, x, y, w, h, txt, t, tailX) {
  var pop = easeBack(seg(t, 0, 0.28));
  ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop);
  rr(ctx, -w / 2, -h / 2, w, h, 22, P.cream, 6, P.ink);
  poly(ctx, [[tailX || 0, h / 2 - 2], [(tailX || 0) + 24, h / 2 + 34], [(tailX || 0) - 14, h / 2 - 2]], P.cream, 6, P.ink);
  text(ctx, txt, 0, 12, Math.min(34, h * 0.42), P.ink, '"Inter", sans-serif', 'center', 800);
  ctx.restore();
}

/* ------------------------------- characters ------------------------------- */
/* Rubber-hose hooded peasant / villager. Feet at (x,y). */
function peasant(ctx, x, y, sc, t, o) {
  o = o || {};
  var bob = wob(t, o.fast ? 15 : 4.5, o.ph || 0, o.fast ? 9 : 3);
  ctx.save(); ctx.translate(x, y + bob); ctx.scale(sc * (o.sx || 1), sc * (o.sy || 1));
  var lean = o.lean || 0;
  ctx.rotate(lean);
  hoseLeg(ctx, -22, -110, -34 - lean * 40, -55, -40, -6, 20, P.robe, -1);
  hoseLeg(ctx, 22, -110, 36 - lean * 40, -55, 42, -6, 20, P.robe, 1);
  // coat/robe body
  ctx.beginPath();
  ctx.moveTo(-56, -108); ctx.quadraticCurveTo(-74, -200, -44, -262);
  ctx.quadraticCurveTo(0, -288, 48, -260);
  ctx.quadraticCurveTo(76, -196, 58, -108); ctx.closePath();
  fs(ctx, o.coat || P.robe, 7, P.ink);
  // belt
  rr(ctx, -58, -152, 116, 18, 6, P.woodDk, 5, P.ink);
  ell(ctx, 0, -143, 12, 10, 0, P.gold, 4, P.ink);
  // arms
  var panic = o.panic || 0;
  hoseArm(ctx, -48, -238, -104, -230 - panic * 40, -116 - panic * 22, -190 - panic * 90, 17, P.robe, -0.8);
  hoseArm(ctx, 48, -238, 104, -230 - panic * 40, 116 + panic * 22, -190 - panic * 90, 17, P.robe, 0.8);
  // head + hood
  ell(ctx, 0, -312, 56, 62, 0, P.hood, 7, P.ink);
  ell(ctx, 0, -304, 42, 48, 0, P.skin, 5, P.ink);
  // hood peak
  poly(ctx, [[-50, -340], [-12, -398], [42, -344]], P.hood, 7, P.ink);
  // beard
  ctx.beginPath(); ctx.moveTo(-32, -286);
  ctx.quadraticCurveTo(0, -222, 34, -286); ctx.quadraticCurveTo(0, -270, -32, -286); ctx.closePath();
  fs(ctx, P.woodDk, 5, P.ink);
  // pie eyes
  var lx = o.lookX || 0, ly = o.lookY || 0;
  pieEye(ctx, -17, -318, panic ? 13 : 10, lx, ly, !!panic);
  pieEye(ctx, 17, -318, panic ? 13 : 10, lx, ly, !!panic);
  // brows
  qline(ctx, -30, -338 - panic * 8, -16, -342 - panic * 14, -4, -336, 4, P.ink);
  qline(ctx, 4, -336, 16, -342 - panic * 14, 30, -338 - panic * 8, 4, P.ink);
  // mouth
  if (panic) ell(ctx, 0, -272, 11, 14, 0, P.ink, 0);
  else qline(ctx, -12, -276, 0, -268, 12, -276, 4, P.ink);
  if (panic) sweatDrop(ctx, 50, -340 + wob(t, 9, 0, 5), 0.9);
  ctx.restore();
}

/* Royal hunter / Jean Chastel. Musket optional. Feet at (x,y). */
function hunter(ctx, x, y, sc, t, o) {
  o = o || {};
  var bob = wob(t, 3.4, o.ph || 0, 3);
  ctx.save(); ctx.translate(x, y + bob); ctx.scale((o.flip ? -sc : sc) * (o.sx || 1), sc * (o.sy || 1));
  hoseLeg(ctx, -22, -118, -30, -60, -36, -6, 21, P.teal, -1);
  hoseLeg(ctx, 22, -118, 34, -60, 40, -6, 21, P.teal, 1);
  // long coat
  ctx.beginPath(); ctx.moveTo(-58, -115);
  ctx.quadraticCurveTo(-66, -200, -48, -266); ctx.lineTo(48, -266);
  ctx.quadraticCurveTo(66, -200, 58, -115); ctx.closePath();
  fs(ctx, P.teal, 7, P.ink);
  poly(ctx, [[-12, -264], [12, -264], [0, -160]], P.cream, 4, P.ink);
  rr(ctx, -56, -158, 112, 17, 5, P.woodDk, 4, P.ink);
  ell(ctx, 0, -149, 11, 9, 0, P.gold, 4, P.ink);
  // arms
  var aim = o.aim || 0;
  hoseArm(ctx, -48, -244, -88, -212 - aim * 20, -106 - aim * 48, -186 - aim * 46, 17, P.teal, -0.6);
  hoseArm(ctx, 48, -244, 96, -220 - aim * 26, 122 + aim * 28, -226 - aim * 48, 17, P.teal, -0.2);
  // head
  ell(ctx, 0, -314, 48, 54, 0, P.skin, 6, P.ink);
  ell(ctx, -46, -306, 10, 14, 0, P.skinSh, 4, P.ink);
  pieEye(ctx, -16, -320, 10, o.lookX || 0.5, 0);
  pieEye(ctx, 16, -320, 10, o.lookX || 0.5, 0);
  qline(ctx, -32, -336, -16, -340, -4, -334, 4, P.ink);
  qline(ctx, 4, -334, 16, -340, 32, -336, 4, P.ink);
  // moustache
  ctx.beginPath(); ctx.moveTo(-28, -286); ctx.quadraticCurveTo(-12, -296, 0, -288);
  ctx.quadraticCurveTo(12, -296, 28, -286); ctx.quadraticCurveTo(12, -278, 0, -284);
  ctx.quadraticCurveTo(-12, -278, -28, -286); ctx.closePath(); fs(ctx, P.woodDk, 4, P.ink);
  // tricorne hat
  ctx.beginPath(); ctx.moveTo(-76, -350); ctx.quadraticCurveTo(-42, -404, 0, -388);
  ctx.quadraticCurveTo(42, -404, 76, -350); ctx.quadraticCurveTo(0, -326, -76, -350); ctx.closePath();
  fs(ctx, P.ink2, 7, P.ink);
  ell(ctx, 0, -356, 52, 14, 0, P.gold, 4, P.ink);
  // musket
  if (o.gun !== false) {
    ctx.save(); ctx.translate(112, -218 - aim * 44); ctx.rotate(-0.08 - aim * 0.12);
    rr(ctx, -96, -7, 240, 13, 4, P.woodDk, 5, P.ink);
    rr(ctx, 96, -11, 76, 20, 3, P.stone, 5, P.ink);
    ell(ctx, -94, 2, 10, 16, 0, P.goldDk, 4, P.ink);
    ctx.restore();
  }
  ctx.restore();
}

/* The Beast: large shaggy wolf-like rubber-hose creature. Feet at (x,y). */
function beast(ctx, x, y, sc, t, o) {
  o = o || {};
  var step = o.walk ? Math.sin(t * 8) : Math.sin(t * 2.4) * 0.25;
  var bob = wob(t, o.walk ? 8 : 3, 0, o.walk ? 10 : 4);
  ctx.save(); ctx.translate(x, y + bob); ctx.scale((o.flip ? -sc : sc) * (o.sx || 1), sc * (o.sy || 1));
  var crouch = o.crouch || 0;
  // tail
  qline(ctx, -108, -175 + crouch * 20, -210 + wob(t, 5, 0, 16), -205 + crouch * 30, -232, -276 + wob(t, 5, 0, 28), 34, P.ink);
  qline(ctx, -108, -175 + crouch * 20, -210 + wob(t, 5, 0, 16), -205 + crouch * 30, -232, -276 + wob(t, 5, 0, 28), 22, P.beastSh);
  poly(ctx, [[-232, -276 + wob(t, 5, 0, 28)], [-262, -248 + wob(t, 5, 0, 28)], [-206, -244 + wob(t, 5, 0, 28)]], P.beastLt, 5, P.ink);
  // legs
  hoseLeg(ctx, -76, -158 + crouch * 26, -94 + step * 26, -78, -100 + step * 40, -6, 26, P.beastSh, -1);
  hoseLeg(ctx, -44, -158 + crouch * 26, -36 - step * 26, -78, -30 - step * 40, -6, 26, P.beast, -1);
  hoseLeg(ctx, 54, -158 + crouch * 26, 70 - step * 26, -78, 78 - step * 40, -6, 26, P.beastSh, 1);
  hoseLeg(ctx, 88, -158 + crouch * 26, 104 + step * 26, -78, 112 + step * 40, -6, 26, P.beast, 1);
  // torso
  ctx.beginPath();
  ctx.moveTo(-120, -150 + crouch * 24);
  ctx.quadraticCurveTo(-148, -250 + crouch * 20, -90, -298 + crouch * 16);
  ctx.quadraticCurveTo(0, -330 + crouch * 16, 96, -296 + crouch * 16);
  ctx.quadraticCurveTo(148, -240 + crouch * 20, 118, -150 + crouch * 24);
  ctx.closePath(); fs(ctx, P.beast, 8, P.ink);
  // shaggy ruff (zigzag)
  ctx.beginPath();
  for (var i = 0; i <= 12; i++) {
    var ang = Math.PI + i * Math.PI / 12;
    var rx = 86, ry = 68;
    var px = 42 + Math.cos(ang) * rx, py = -282 + crouch * 16 + Math.sin(ang) * ry;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px + (i % 2 ? -8 : 8), py + (i % 2 ? -14 : 12));
  }
  ctx.closePath(); fs(ctx, P.beastLt, 6, P.ink);
  // head + snout (pointing right)
  ctx.save(); ctx.translate(84, -300 + crouch * 16);
  // ears
  poly(ctx, [[-48, -44], [-78, -134], [-6, -66]], P.beastSh, 7, P.ink);
  poly(ctx, [[10, -52], [-6, -128], [46, -58]], P.beastSh, 7, P.ink);
  // head
  ell(ctx, 0, -16, 68, 60, -0.08, P.beast, 8, P.ink);
  // snout
  ctx.beginPath(); ctx.moveTo(38, -18);
  ctx.quadraticCurveTo(122, -34, 154, 6);
  ctx.quadraticCurveTo(134, 44, 46, 36); ctx.closePath();
  fs(ctx, P.beastLt, 7, P.ink);
  // nose
  ell(ctx, 152, 4, 16, 12, -0.15, P.ink, 0);
  // jaw + fangs
  qline(ctx, 52, 20, 108, 34, 146, 18, 5, P.ink);
  poly(ctx, [[82, 24], [92, 52], [100, 26]], P.white, 4, P.ink);
  poly(ctx, [[116, 26], [124, 50], [132, 22]], P.white, 4, P.ink);
  // glowing eyes
  ell(ctx, 14, -38, 16, 13, -0.2, P.goldLt, 5, P.ink);
  ell(ctx, 48, -36, 14, 12, -0.2, P.goldLt, 5, P.ink);
  ell(ctx, 18, -38, 5, 10, 0, P.ink, 0);
  ell(ctx, 50, -36, 4, 9, 0, P.ink, 0);
  qline(ctx, -8, -60, 18, -70, 42, -58, 6, P.ink);
  ctx.restore();
  ctx.restore();
}

function abbot(ctx, x, y, sc, t, o) {
  o = o || {};
  ctx.save(); ctx.translate(x, y + wob(t, 2.4, 0, 2)); ctx.scale(sc, sc);
  ell(ctx, 0, -132, 72, 132, 0, P.ink2, 7, P.ink);
  poly(ctx, [[-70, -110], [0, -260], [70, -110]], P.ink2, 7, P.ink);
  ell(ctx, 0, -268, 44, 50, 0, P.skin, 6, P.ink);
  ell(ctx, 0, -286, 44, 30, 0, P.ink2, 6, P.ink);
  pieEye(ctx, -15, -270, 9, o.lookX || 0, 0);
  pieEye(ctx, 15, -270, 9, o.lookX || 0, 0);
  qline(ctx, -12, -246, 0, -240, 12, -246, 4, P.ink);
  hoseArm(ctx, -58, -198, -98, -168, -70, -132, 16, P.ink2, 0.4);
  hoseArm(ctx, 58, -198, 104, -170, 62, -146, 16, P.ink2, 0.2);
  // parchment + quill
  ctx.save(); ctx.translate(62, -148); ctx.rotate(-0.12);
  rr(ctx, -44, -54, 88, 108, 4, P.paper, 5, P.ink);
  for (var i = 0; i < 5; i++) line(ctx, -30, -32 + i * 18, 28, -32 + i * 18, 3, P.ink2);
  ctx.restore();
  ctx.restore();
}

function surgeon(ctx, x, y, sc, t) {
  ctx.save(); ctx.translate(x, y + wob(t, 2, 0, 2)); ctx.scale(sc, sc);
  hoseLeg(ctx, -20, -110, -26, -55, -30, -5, 18, P.stone, -1);
  hoseLeg(ctx, 20, -110, 28, -55, 32, -5, 18, P.stone, 1);
  rr(ctx, -52, -252, 104, 142, 22, P.cream, 7, P.ink);
  for (var i = 0; i < 4; i++) line(ctx, 0, -236 + i * 32, 0, -122, 3, P.stone);
  ell(ctx, 0, -300, 46, 52, 0, P.skin, 6, P.ink);
  ell(ctx, -18, -308, 16, 16, 0, 'rgba(159,180,196,0.55)', 4, P.ink);
  ell(ctx, 18, -308, 16, 16, 0, 'rgba(159,180,196,0.55)', 4, P.ink);
  line(ctx, -2, -308, 2, -308, 4, P.ink);
  pieEye(ctx, -18, -308, 7, 0, 0);
  pieEye(ctx, 18, -308, 7, 0, 0);
  qline(ctx, -12, -278, 0, -272, 12, -278, 4, P.ink);
  ell(ctx, 0, -352, 46, 12, 0, P.ink2, 5, P.ink);
  hoseArm(ctx, -50, -226, -92, -196, -70, -150, 15, P.cream, 0.5);
  hoseArm(ctx, 50, -226, 96, -192, 86, -146, 15, P.cream, -0.3);
  ctx.restore();
}

function king(ctx, x, y, sc, t) {
  ctx.save(); ctx.translate(x, y + wob(t, 2, 0, 2)); ctx.scale(sc, sc);
  poly(ctx, [[-90, -260], [-120, -20], [120, -20], [90, -260]], P.rust, 7, P.ink);
  poly(ctx, [[-90, -260], [-40, -210], [0, -240], [40, -210], [90, -260]], P.white, 5, P.ink);
  ell(ctx, 0, -316, 48, 54, 0, P.skin, 6, P.ink);
  poly(ctx, [[-48, -348], [-52, -412], [-26, -376], [0, -424], [26, -376], [52, -412], [48, -348]], P.gold, 6, P.ink);
  ell(ctx, 0, -378, 9, 9, 0, P.rust, 4, P.ink);
  pieEye(ctx, -16, -320, 9, 0, 0); pieEye(ctx, 16, -320, 9, 0, 0);
  qline(ctx, -16, -288, 0, -278, 16, -288, 4, P.ink);
  hoseArm(ctx, -70, -230, -110, -196, -104, -156, 16, P.rust, 0.4);
  hoseArm(ctx, 70, -230, 110, -196, 104, -156, 16, P.rust, -0.4);
  ctx.restore();
}

/* ------------------------------- environments ------------------------------- */
function tree(ctx, x, y, sc, dark) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  rr(ctx, -13, -150, 26, 150, 4, P.woodDk, 5, P.ink);
  var c = dark ? P.navy2 : P.tealDk;
  ell(ctx, 0, -205, 78, 62, 0, c, 6, P.ink);
  ell(ctx, -48, -168, 52, 42, 0, c, 6, P.ink);
  ell(ctx, 48, -170, 52, 42, 0, c, 6, P.ink);
  ctx.restore();
}
function cottage(ctx, x, y, sc, night) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  rr(ctx, -72, -110, 144, 110, 4, P.paperDk, 6, P.ink);
  poly(ctx, [[-92, -108], [0, -196], [92, -108]], P.woodDk, 7, P.ink);
  rr(ctx, -22, -74, 44, 74, 4, P.wood, 5, P.ink);
  rr(ctx, -58, -88, 26, 26, 3, night ? P.goldLt : P.cream, 4, P.ink);
  rr(ctx, 32, -88, 26, 26, 3, night ? P.goldLt : P.cream, 4, P.ink);
  ctx.restore();
}
function church(ctx, x, y, sc, night) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  rr(ctx, -80, -200, 160, 200, 3, P.stoneDk, 6, P.ink);
  poly(ctx, [[-90, -200], [0, -278], [90, -200]], P.woodDk, 6, P.ink);
  rr(ctx, -26, -100, 52, 100, 26, P.woodDk, 5, P.ink);
  rr(ctx, -26, -330, 52, 140, 3, P.stone, 6, P.ink);
  poly(ctx, [[-34, -330], [0, -410], [34, -330]], P.woodDk, 6, P.ink);
  if (night) ell(ctx, 0, -300, 14, 14, 0, P.goldLt, 4, P.ink);
  ctx.restore();
}
function village(ctx, W, H, t, night, ground) {
  var gy = ground || H * 0.80;
  ctx.save();
  var g = ctx.createLinearGradient(0, 0, 0, gy);
  if (night) { g.addColorStop(0, P.navy); g.addColorStop(1, P.wall2); }
  else { g.addColorStop(0, '#dfd1ae'); g.addColorStop(1, P.paper); }
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, gy);
  // moon
  if (night) {
    ell(ctx, W * 0.78, H * 0.16, 62, 62, 0, P.goldLt, 5, P.goldDk);
    ell(ctx, W * 0.80, H * 0.15, 52, 52, 0, P.navy, 0);
    var r = rng(19);
    for (var s = 0; s < 40; s++) ell(ctx, r() * W, r() * gy * 0.7, 2 + r() * 2, 2 + r() * 2, 0, P.cream, 0);
  }
  // rolling hills
  ctx.beginPath(); ctx.moveTo(0, gy);
  for (var x = 0; x <= W; x += 24) ctx.lineTo(x, gy - 60 - 36 * Math.sin(x * 0.005 + (night ? 1 : 0)));
  ctx.lineTo(W, gy); ctx.closePath(); fs(ctx, night ? P.navy2 : P.paperDk, 0);
  // church + village
  church(ctx, W * 0.72, gy + 10, (W > 1200 ? 0.8 : 0.58), night);
  cottage(ctx, W * 0.18, gy + 12, W > 1200 ? 1.05 : 0.75, night);
  cottage(ctx, W * 0.42, gy + 8, W > 1200 ? 0.85 : 0.62, night);
  cottage(ctx, W * 0.90, gy + 14, W > 1200 ? 0.9 : 0.65, night);
  tree(ctx, W * 0.06, gy + 12, W > 1200 ? 1.15 : 0.8, night);
  tree(ctx, W * 0.57, gy + 10, W > 1200 ? 0.9 : 0.66, night);
  // ground
  ctx.fillStyle = night ? P.wall2 : P.paperDk; ctx.fillRect(0, gy, W, H - gy);
  line(ctx, 0, gy, W, gy, 8, P.ink);
  ctx.restore();
}
function forest(ctx, W, H, t, night, ground) {
  var gy = ground || H * 0.81;
  ctx.save();
  var g = ctx.createLinearGradient(0, 0, 0, gy);
  if (night) { g.addColorStop(0, P.navy); g.addColorStop(1, P.wall2); }
  else { g.addColorStop(0, '#e8dcc0'); g.addColorStop(1, P.paper); }
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, gy);
  var r = rng(404);
  for (var i = 0; i < 14; i++) {
    var tx = (i / 13) * (W + 160) - 80 + wob(t, 0.4, i, 4);
    var sc = (W > 1200 ? 1.0 : 0.72) * (0.65 + r() * 0.7);
    tree(ctx, tx, gy + 8, sc, night);
  }
  // ground mist
  ctx.save(); ctx.globalAlpha = 0.30;
  for (var m = 0; m < 5; m++) {
    var mx = ((m * 420 + t * 18) % (W + 500)) - 250;
    ell(ctx, mx, gy - 24 + Math.sin(t + m) * 8, 210, 34, 0, night ? P.ice : P.cream, 0);
  }
  ctx.restore();
  ctx.fillStyle = night ? P.wall2 : P.paperDk; ctx.fillRect(0, gy, W, H - gy);
  line(ctx, 0, gy, W, gy, 8, P.ink);
  ctx.restore();
}
function mapCard(ctx, x, y, w, h, t) {
  ctx.save(); ctx.translate(x, y);
  rr(ctx, 0, 0, w, h, 16, P.paper, 8, P.ink);
  rr(ctx, 14, 14, w - 28, h - 28, 10, P.cream, 3, P.goldDk);
  // hand-drawn France outline (stylised)
  var pts = [[0.30,0.16],[0.52,0.10],[0.70,0.14],[0.78,0.30],[0.72,0.46],
             [0.80,0.60],[0.70,0.84],[0.50,0.90],[0.32,0.84],[0.20,0.66],[0.16,0.42]];
  ctx.beginPath();
  for (var i = 0; i < pts.length; i++) {
    var px = pts[i][0] * w, py = pts[i][1] * h;
    if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }
  ctx.closePath(); fs(ctx, '#e9dcb8', 5, P.ink);
  // Gévaudan (south-central) pulse
  var gx = w * 0.56, gy = h * 0.68;
  ell(ctx, gx, gy, 18 + wob(t, 4, 0, 4), 18 + wob(t, 4, 0, 4), 0, 'rgba(176,81,47,0.35)', 0);
  ell(ctx, gx, gy, 10, 10, 0, P.rust, 4, P.ink);
  text(ctx, 'GÉVAUDAN', gx + 22, gy + 8, Math.round(w * 0.055), P.rust, '"Oswald", sans-serif', 'left', 700);
  text(ctx, '1764–1767', w * 0.5, h - 22, Math.round(w * 0.05), P.ink2, '"IBM Plex Mono", monospace', 'center', 600);
  text(ctx, 'SOUTHERN FRANCE', w * 0.5, 52, Math.round(w * 0.055), P.ink, '"Playfair Display", serif', 'center', 700);
  ctx.restore();
}
function bullet(ctx, x, y, sc, t, halo) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.35 + wob(t, 2, 0, 0.06)); ctx.scale(sc, sc);
  if (halo) starburst(ctx, 0, 0, 130, t, 16);
  ctx.beginPath();
  ctx.moveTo(-58, -24); ctx.lineTo(32, -24);
  ctx.quadraticCurveTo(82, -24, 88, 0);
  ctx.quadraticCurveTo(82, 24, 32, 24);
  ctx.lineTo(-58, 24); ctx.closePath();
  var g = ctx.createLinearGradient(0, -26, 0, 26);
  g.addColorStop(0, P.white); g.addColorStop(0.45, '#c7ced6'); g.addColorStop(1, P.stone);
  fs(ctx, g, 7, P.ink);
  line(ctx, -44, -14, 40, -14, 4, P.white);
  sparkle(ctx, 54, -16, 20, t, P.white);
  ctx.restore();
}
function medal(ctx, x, y, sc, t) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  qline(ctx, 0, -140, 12, -84, 0, -52, 5, P.rust);
  ell(ctx, 0, 0, 52, 58, 0, P.gold, 7, P.ink);
  ell(ctx, 0, 0, 38, 44, 0, P.goldLt, 4, P.goldDk);
  ell(ctx, 0, -10, 13, 16, 0, P.cream, 3, P.goldDk);
  poly(ctx, [[-22, 28], [0, 4], [22, 28]], P.cream, 3, P.goldDk);
  sparkle(ctx, 42, -34, 14, t, P.white);
  ctx.restore();
}
function parchmentCard(ctx, x, y, w, h, title, lines, t, rot) {
  ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(rot || 0); ctx.translate(-w / 2, -h / 2);
  rr(ctx, 8, 10, w, h, 10, 'rgba(36,29,22,0.25)', 0);
  rr(ctx, 0, 0, w, h, 10, P.paper, 7, P.ink);
  rr(ctx, 18, 18, w - 36, h - 36, 5, P.cream, 2, P.goldDk);
  text(ctx, title, w / 2, 74, Math.round(w * 0.075), P.rust, '"Playfair Display", serif', 'center', 700);
  line(ctx, 46, 92, w - 46, 92, 3, P.goldDk);
  var step = (h - 150) / Math.max(1, lines.length);
  for (var i = 0; i < lines.length; i++) {
    text(ctx, lines[i], w / 2, 130 + i * step, Math.round(w * 0.048), P.ink2, '"IBM Plex Mono", monospace', 'center', 600);
  }
  ctx.restore();
}
function headline(ctx, str, x, y, size, t, t0, col, align, fontName) {
  var p = easeBack(seg(t, t0 || 0, (t0 || 0) + 0.45));
  if (p <= 0.001) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(p, p);
  text(ctx, str, 0, 0, size, col || P.cream, fontName || '"Playfair Display", serif', align || 'center', 900, Math.max(5, size * 0.08));
  ctx.restore();
}
function mythStamp(ctx, x, y, sc, txt, t) {
  var p = easeBack(seg(t, 0, 0.3));
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.16); ctx.scale(sc * p, sc * p);
  rr(ctx, -130, -46, 260, 92, 8, 'rgba(176,81,47,0.10)', 6, P.rust);
  text(ctx, txt, 0, 16, 42, P.rust, '"Oswald", sans-serif', 'center', 900);
  ctx.restore();
}

/* ============================ v2 ANIMATION PRIMITIVES ============================
   All state-free, deterministic functions of t. Built for Tom & Jerry-style
   squash, camera, lighting, follow-through and stage depth. */

/* Closed-form damped spring: 0 at t<=0, overshoots then settles at 1. */
function spring(t, k, damp) {
  if (t <= 0) return 0;
  var w = k || 12, z = damp === undefined ? 0.45 : damp;
  var wd = w * Math.sqrt(Math.max(0.01, 1 - z * z));
  return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t));
}
/* Held "on twos" time for classic cartoon snapping. */
function onTwos(t, fps) { return Math.floor(t * (fps || 12)) / (fps || 12); }
/* Quadratic Bezier point for motion arcs. */
function arcPoint(p0, c, p1, p) {
  var q = 1 - p;
  return [q * q * p0[0] + 2 * q * p * c[0] + p * p * p1[0],
          q * q * p0[1] + 2 * q * p * c[1] + p * p * p1[1]];
}
/* Camera transform: pan, zoom, subtle roll and deterministic shake.
   Call g.restore() after drawing the scene. */
function camera(g, W, H, c) {
  c = c || {};
  g.save();
  var sh = c.shake || 0;
  var dx = sh ? wob(c.t || 0, 37, 1.3, sh) : 0;
  var dy = sh ? wob(c.t || 0, 43, 2.7, sh * 0.7) : 0;
  g.translate(W / 2 + (c.panX || 0) + dx, H / 2 + (c.panY || 0) + dy);
  g.rotate(c.roll || 0);
  var z = c.zoom || 1;
  g.scale(z, z);
  g.translate(-W / 2, -H / 2);
}
/* Scripted lighting wash (lantern, moon, fire glow). */
function lightWash(g, W, H, x, y, r, col, alpha) {
  var gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, col || 'rgba(240,205,126,0.32)');
  gr.addColorStop(0.55, col ? col.replace(/[\d.]+\)$/, '0.10)') : 'rgba(240,205,126,0.10)');
  gr.addColorStop(1, 'rgba(240,205,126,0)');
  g.save(); g.globalAlpha = alpha === undefined ? 1 : alpha;
  g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore();
}
/* Ground contact shadow so figures never float. */
function contactShadow(g, x, y, rx, alpha) {
  g.save(); g.globalAlpha = alpha === undefined ? 0.34 : alpha;
  ell(g, x, y, rx, Math.max(9, rx * 0.17), 0, 'rgba(36,29,22,0.9)', 0);
  g.restore();
}
/* Seeded deterministic paper grain + subtle film weave (no frame state). */
function grainOverlay(g, W, H, t, seed, alpha) {
  var r = rng(seed || 909);
  g.save(); g.globalAlpha = alpha === undefined ? 0.07 : alpha;
  for (var i = 0; i < 110; i++) {
    var x = (r() * W + wob(t, 0.7, i, 2)) % W;
    var y = (r() * H + wob(t, 0.5, i + 3, 2)) % H;
    g.fillStyle = i % 3 ? P.ink : P.cream;
    g.fillRect(x, y, 1.5 + r() * 2.2, 1.5 + r() * 2.2);
  }
  g.restore();
}
/* Expanding dust / smoke puff at a footfall or slam. */
function dustPuff(g, x, y, t, t0, n, sc) {
  var p = seg(t, t0, t0 + 0.42);
  if (p <= 0 || p >= 1) return;
  var r = rng(Math.round((t0 + 1) * 100));
  g.save(); g.globalAlpha = (1 - easeIn(p)) * 0.55;
  for (var i = 0; i < (n || 5); i++) {
    var a = -Math.PI + (i / Math.max(1, (n || 5) - 1)) * Math.PI;
    var d = (32 + r() * 48) * easeOut(p) * (sc || 1);
    ell(g, x + Math.cos(a) * d, y - Math.abs(Math.sin(a)) * d * 0.6 - p * 18,
        (14 + r() * 16) * (0.6 + p) * (sc || 1), (10 + r() * 12) * (0.6 + p) * (sc || 1),
        0, P.mist, 2, P.ink2);
  }
  g.restore();
}
/* Deterministic blink factor: 0 open, 1 closed, brief at seeded moments. */
function blink(t, seed) {
  var period = 3.1 + hash(seed || 7) * 1.4;
  var ph = (t + hash((seed || 7) + 19) * period) % period;
  return ph < 0.11 ? Math.sin(Math.PI * ph / 0.11) : 0;
}
/* Parallax forest with three depth planes (far mist, mid trees, near trunks). */
function parallaxForest(g, W, H, t, night, ground, panX) {
  var gy = ground || H * 0.81;
  var px = panX || 0;
  g.save();
  var gr = g.createLinearGradient(0, 0, 0, gy);
  if (night) { gr.addColorStop(0, P.navy); gr.addColorStop(1, P.wall2); }
  else { gr.addColorStop(0, '#e0d3b3'); gr.addColorStop(1, P.paper); }
  g.fillStyle = gr; g.fillRect(0, 0, W, gy);
  if (night) {
    g.save(); g.globalAlpha = 0.85;
    ell(g, W * 0.78 - px * 0.05, H * 0.16, 62, 62, 0, P.goldLt, 4, P.goldDk);
    ell(g, W * 0.80 - px * 0.05, H * 0.15, 52, 52, 0, P.navy, 0);
    g.restore();
    var sr = rng(23);
    for (var s = 0; s < 34; s++) ell(g, (sr() * W - px * 0.03 + W) % W, sr() * gy * 0.65, 1.5 + sr() * 2, 1.5 + sr() * 2, 0, P.cream, 0);
  }
  // far plane: washed-out ridges
  g.save(); g.globalAlpha = night ? 0.35 : 0.45;
  g.beginPath(); g.moveTo(0, gy);
  for (var x = 0; x <= W; x += 32) g.lineTo(x, gy - 120 - 42 * Math.sin((x + px * 0.12) * 0.004));
  g.lineTo(W, gy); g.closePath(); g.fillStyle = night ? P.wall2 : P.paperDk; g.fill();
  g.restore();
  // mid plane: tree row
  var r = rng(404);
  for (var i = 0; i < 12; i++) {
    var tx = ((i / 11) * (W + 180) - 90 - px * 0.35 + wob(t, 0.35, i, 3) + W * 3) % (W + 180) - 90;
    var sc = (W > 1200 ? 0.86 : 0.62) * (0.6 + r() * 0.65);
    tree(g, tx, gy + 8, sc, night);
  }
  // ground mist
  g.save(); g.globalAlpha = night ? 0.24 : 0.30;
  for (var m = 0; m < 5; m++) {
    var mx = ((m * 420 + t * 18 - px * 0.6) % (W + 500) + (W + 500)) % (W + 500) - 250;
    ell(g, mx, gy - 24 + Math.sin(t + m) * 8, 210, 32, 0, night ? P.ice : P.cream, 0);
  }
  g.restore();
  g.fillStyle = night ? P.wall2 : P.paperDk; g.fillRect(0, gy, W, H - gy);
  line(g, 0, gy, W, gy, 8, P.ink);
  // near plane: two foreground trunks for depth
  g.save(); g.globalAlpha = 0.92;
  rr(g, -30 - px * 0.9, gy - 720, 56, 760, 6, P.ink2, 5, P.ink);
  rr(g, W - 26 - px * 0.9, gy - 620, 48, 660, 6, P.ink2, 5, P.ink);
  g.restore();
  g.restore();
}

/* Original red devil imp — reaction host for non-tragedy beats only. */
function imp(g, x, y, sc, t, o) {
  o = o || {};
  var bounce = wob(t, o.fast ? 12 : 5, o.ph || 0, o.fast ? 14 : 6);
  var sl = typeof impactSquash === 'function' ? impactSquash(t, o.hit || -99, 0.22) : {sx: 1, sy: 1};
  g.save(); g.translate(x, y + bounce); g.scale((o.flip ? -sc : sc) * sl.sx, sc * sl.sy);
  // tail with follow-through
  qline(g, -38, -110, -110 + wob(t - 0.12, 6, 0, 16), -160 + wob(t - 0.12, 5, 1, 14),
        -118 + wob(t - 0.22, 5, 2, 26), -230 + wob(t - 0.22, 5, 3, 18), 13, P.red);
  poly(g, [[-118 + wob(t - 0.22, 5, 2, 26), -230 + wob(t - 0.22, 5, 3, 18)],
          [-152 + wob(t - 0.22, 5, 2, 26), -234 + wob(t - 0.22, 5, 3, 18)],
          [-126 + wob(t - 0.22, 5, 2, 26), -204 + wob(t - 0.22, 5, 3, 18)]], P.red, 5, P.ink);
  // hose legs + boots
  hoseLeg(g, -22, -96, -30 + wob(t, 7, 0, 8), -48, -36, -6, 15, P.red, -1);
  hoseLeg(g, 22, -96, 30 - wob(t, 7, 0, 8), -48, 36, -6, 15, P.red, 1);
  // round body
  ell(g, 0, -156, 56, 66, 0, P.red, 7, P.ink);
  ell(g, 0, -138, 32, 38, 0, P.rustLt, 0);
  // arms
  hoseArm(g, -48, -178, -90, -152 - (o.cheer || 0) * 50, -100, -110 - (o.cheer || 0) * 90, 13, P.red, -0.7);
  hoseArm(g, 48, -178, 90, -152 - (o.cheer || 0) * 50, 100, -110 - (o.cheer || 0) * 90, 13, P.red, 0.7);
  // head + horns
  ell(g, 0, -264, 50, 52, 0, P.red, 7, P.ink);
  poly(g, [[-42, -296], [-66, -366], [-16, -312]], P.gold, 6, P.ink);
  poly(g, [[42, -296], [66, -366], [16, -312]], P.gold, 6, P.ink);
  // pie eyes with blink
  var bl = blink(t, o.seed || 3);
  if (bl > 0.7) { line(g, -30, -268, -10, -268, 5, P.ink); line(g, 10, -268, 30, -268, 5, P.ink); }
  else {
    pieEye(g, -19, -270, 12 * (1 - bl * 0.8), o.lookX || 0, o.lookY || 0, !!(o.wide));
    pieEye(g, 19, -270, 12 * (1 - bl * 0.8), o.lookX || 0, o.lookY || 0, !!(o.wide));
  }
  qline(g, -30, -292, -18, -298, -6, -290, 4, P.ink);
  qline(g, 6, -290, 18, -298, 30, -292, 4, P.ink);
  if (o.gasp) ell(g, 0, -232, 11, 15, 0, P.ink, 0);
  else qline(g, -20, -230, 0, -216, 20, -232, 5, P.cream);
  g.restore();
}

/* Word-emphasis caption bar: key words glow gold, rest cream. HTML-escaped. */
function captionBarV2(g, W, H, str, size, emphasis) {
  var box = document.getElementById('caption');
  if (!box) return;
  if (!str) { box.style.display = 'none'; return; }
  box.style.display = 'block';
  box.style.fontSize = (size || 44) + 'px';
  var words = String(str).split(' ');
  var keys = (emphasis || []).map(function (s) { return String(s).toLowerCase().replace(/[^a-z0-9']/g, ''); });
  var esc = function (s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var html = words.map(function (w) {
    var bare = w.toLowerCase().replace(/[^a-z0-9']/g, '');
    return keys.indexOf(bare) >= 0 ? '<em>' + esc(w) + '</em>' : esc(w);
  }).join(' ');
  box.innerHTML = html;
}

/* Final grade pass: subtle grain + vignette + film gate borders. */
function finalGrade(g, W, H, t, seed) {
  grainOverlay(g, W, H, t, seed || 909, 0.06);
  vignette(g, W, H, 0.32);
  filmBorders(g, W, H, t);
}
