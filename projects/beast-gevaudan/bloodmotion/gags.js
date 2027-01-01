/* Deterministic slapstick gag library for bloodmotion (canvas 2D).
   @dark-history-mysteries — rubber-hose v2. Every value is a pure function of t.
   No Math.random, no Date.now, no external assets. Gags never land on death/illness beats. */
'use strict';

/* Anticipation -> smear -> impact -> settle envelope for a gag starting at t0.
   Returns {wind, launch, hit, settle, phase}. */
function gagPhase(t, t0, dur) {
  var d = dur || 0.9;
  var u = (t - t0) / d;
  return {
    u: u,
    wind: seg(u, 0.00, 0.22),
    launch: seg(u, 0.22, 0.52),
    hit: seg(u, 0.50, 0.62),
    settle: seg(u, 0.62, 1.00)
  };
}

/* Squash-and-stretch factors around an impact: volume-preserving (sx*sy ~= 1). */
function impactSquash(t, t0, amp) {
  var a = amp === undefined ? 0.28 : amp;
  var p = gagPhase(t, t0, 0.55);
  if (p.u < 0 || p.u > 1) return {sx: 1, sy: 1};
  var wind = 1 + a * 0.45 * Math.sin(Math.PI * p.wind);
  var stretch = 1 - a * 0.75 * Math.sin(Math.PI * p.launch);
  var sq = 1 + a * Math.sin(Math.PI * p.hit) - a * 0.35 * Math.sin(Math.PI * p.settle);
  var sx = wind * stretch * sq;
  return {sx: sx, sy: 1 / sx};
}

/* Plaque / card slam with overshoot and impact dust. */
function slamCard(g, x, y, w, h, label, t, t0, col, txtCol) {
  var p = seg(t, t0, t0 + 0.22);
  if (p <= 0.001) return;
  var sc = easeBack(p);
  var sl = impactSquash(t, t0 + 0.16, 0.22);
  g.save();
  g.translate(x + w / 2, y + h / 2);
  g.scale(sc * sl.sx, sc * sl.sy);
  g.translate(-w / 2, -h / 2);
  rr(g, 8, 12, w, h, 12, 'rgba(36,29,22,0.35)', 0);
  rr(g, 0, 0, w, h, 12, col || P.paper, 7, P.ink);
  rr(g, 14, 14, w - 28, h - 28, 8, P.cream, 2, P.goldDk);
  text(g, label, w / 2, h / 2 + Math.round((txtCol ? 16 : 14)), Math.min(54, Math.round(w / Math.max(6, label.length * 0.62))),
       txtCol || P.ink, '"Oswald", sans-serif', 'center', 900);
  g.restore();
  if (t >= t0 + 0.16) dustPuff(g, x + w / 2, y + h + 6, t, t0 + 0.16, 7, 1.0);
  if (t >= t0 + 0.16 && t <= t0 + 0.36) impactStar(g, x + w / 2, y + h / 2, 130, t, t0 + 0.16);
}

/* Two-faced plaque flip (e.g. "700 YEARS" -> "3 YEARS"), deterministic. */
function flipCard(g, x, y, w, h, front, back, t, t0, t1) {
  var p = seg(t, t0, t1);
  var ang = p * Math.PI * 2;
  var face = p < 0.5 ? front : back;
  var sx = Math.max(0.03, Math.abs(Math.cos(ang)));
  g.save();
  g.translate(x + w / 2, y + h / 2);
  g.scale(sx, 1);
  g.rotate(Math.sin(ang) * 0.12);
  rr(g, -w / 2, -h / 2, w, h, 12, p < 0.5 ? P.paper : P.rust, 7, P.ink);
  rr(g, -w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 8, P.cream, 2, P.goldDk);
  text(g, face, 0, 16, Math.min(56, Math.round(w / Math.max(5, face.length * 0.6))),
       p < 0.5 ? P.ink : P.cream, '"Oswald", sans-serif', 'center', 900);
  g.restore();
  if (p >= 0.5 && p < 0.72) dustPuff(g, x + w / 2, y + h + 4, t, t0 + (t1 - t0) * 0.5, 5, 0.7);
}

/* Rubber-hose rubber stamp with overshoot, slight tilt and ink halo. */
function stampGag(g, x, y, label, t, t0, col) {
  var p = seg(t, t0, t0 + 0.24);
  if (p <= 0.001) return;
  var sc = easeBack(p) * (1 + 0.10 * Math.exp(-Math.max(0, t - t0 - 0.2) * 9));
  g.save();
  g.translate(x, y);
  g.rotate(-0.14);
  g.scale(sc, sc);
  rr(g, -150, -52, 300, 104, 10, 'rgba(176,81,47,0.10)', 7, col || P.rust);
  text(g, label, 0, 18, 48, col || P.rust, '"Oswald", sans-serif', 'center', 900);
  g.restore();
  if (t >= t0 + 0.18 && t <= t0 + 0.38) impactStar(g, x, y, 155, t, t0 + 0.18);
}

/* Spring boing trajectory: travel from (x0,y0) to (x1,y1) with arc + squash. */
function boingArc(g, t, t0, dur, x0, y0, x1, y1, arcH, drawFn) {
  var p = seg(t, t0, t0 + dur);
  if (p <= 0 || p >= 1) return;
  var q = easeOut(p);
  var x = lerp(x0, x1, q);
  var y = lerp(y0, y1, q) - Math.sin(Math.PI * p) * (arcH || 220);
  var sl = impactSquash(t, t0 + dur * 0.96, 0.22);
  g.save(); g.translate(x, y); g.scale(sl.sx, sl.sy);
  drawFn(g, p);
  g.restore();
  if (p > 0.12 && p < 0.95) {
    g.save(); g.globalAlpha = 0.18 * (1 - p);
    speedLines(g, 1080, 1920, t, P.ice);
    g.restore();
  }
}

/* Wind-up -> zip -> smear trail for a painter/arm/chase cycle. */
function windupZip(g, t, t0, dur, x, y, drawFn) {
  var p = seg(t, t0, t0 + dur);
  if (p <= 0 || p >= 1) return;
  if (p < 0.35) {
    var w = p / 0.35;
    g.save(); g.translate(x - 22 * Math.sin(Math.PI * w), y);
    g.rotate(-0.25 * Math.sin(Math.PI * w));
    drawFn(g, 0.4); g.restore();
  } else if (p < 0.78) {
    var z = (p - 0.35) / 0.43;
    for (var i = 3; i >= 0; i--) {
      g.save(); g.globalAlpha = 0.14 + 0.18 * (3 - i) / 3;
      g.translate(x + i * 34 * z, y + Math.sin(i + t * 30) * 4);
      g.scale(1.06 - i * 0.03, 0.94 + i * 0.02);
      drawFn(g, i); g.restore();
    }
  } else {
    var s = impactSquash(t, t0 + dur * 0.78, 0.25);
    g.save(); g.translate(x, y); g.scale(s.sx, s.sy); drawFn(g, 9); g.restore();
    dustPuff(g, x, y + 20, t, t0 + dur * 0.78, 5, 0.75);
  }
}

/* Chase run cycle: leg-wheel + dust + body lean, no state. */
function chaseRun(g, t, t0, t1, x0, x1, y, drawChar) {
  if (t < t0 || t > t1) return;
  var p = seg(t, t0, t1);
  var x = lerp(x0, x1, p);
  var stride = Math.sin(t * 26);
  var lean = -0.14 - 0.05 * Math.sin(t * 26);
  g.save(); g.translate(x, y + Math.abs(stride) * -12);
  g.rotate(lean);
  drawChar(g, t, stride);
  g.restore();
  if (Math.floor(t * 12) % 2 === 0) dustPuff(g, x - 60 * Math.sign(x1 - x0), y, t, t - 0.32, 3, 0.45);
}

/* Impact comic star + radial shock ring. */
function impactStar(g, x, y, r, t, t0) {
  var p = seg(t, t0, t0 + 0.28);
  if (p <= 0 || p >= 1) return;
  var a = 1 - easeIn(p);
  g.save(); g.globalAlpha = a; g.translate(x, y);
  star(g, 0, 0, r * (0.55 + 0.65 * easeOut(p)), 10, t0 * 3, P.goldLt, 6);
  stroke(g, 5, P.rust);
  g.beginPath(); g.arc(0, 0, r * (0.4 + 1.1 * p), 0, Math.PI * 2); g.stroke();
  g.restore();
}

/* Comic onomatopoeia via PLAY_XB (no Bangers digits). */
function powWord(g, x, y, word, t, t0, size) {
  var p = seg(t, t0, t0 + 0.38);
  if (p <= 0 || p >= 1) return;
  var sc = easeBack(p / 0.35);
  g.save(); g.globalAlpha = 1 - easeIn(seg(p, 0.72, 1));
  g.translate(x, y); g.rotate(-0.12); g.scale(sc, sc);
  text(g, word, 0, 0, size || 86, P.goldLt, '"Oswald", sans-serif', 'center', 900, 10);
  g.restore();
}

/* Chapter transition: ink tear with jagged edge + starburst accent. */
function inkTear(g, t, cut, W, H) {
  var p = seg(t, cut - 0.18, cut + 0.18);
  if (p <= 0 || p >= 1) return;
  g.save(); g.fillStyle = P.ink;
  var x = -W * 0.6 + p * (W * 1.8);
  g.beginPath(); g.moveTo(x - 260, 0);
  for (var i = 0; i <= 10; i++) {
    var yy = (i / 10) * H;
    g.lineTo(x + (i % 2 ? -38 : 24) + yy * 0.18, yy);
  }
  g.lineTo(x - 520, H); g.closePath(); g.fill();
  g.restore();
}
