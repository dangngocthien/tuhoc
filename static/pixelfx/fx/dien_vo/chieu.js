// Chiêu thức tu tiên cho Diễn Võ Trường. Gốc (0,0) là chân người ra chiêu, hướng sang phải;
// mục tiêu đứng ở x = dist. meta.impact = giây trúng đòn.
import { PAL, fit, TAU, WHITE, Rng, clamp, lerp, seg, ease, bump, bolt, forks,
  Particles, Lights, P, sparkle, flare, band, crystal } from "../../core/index.js";

const hai = (name, desc, pal, duration, impact, make, seed = 3) => ({
  meta: { name, desc, tags: ["dien-vo"], size: [300, 170], origin: [46, 142], duration, loop: false, fps: 30,
    bg: "dark", impact, options: { palette: pal, seed, dist: 192 } },
  create(o) {
    const C = fit(o.palette, 8), R = new Rng(o.seed), D = o.dist;
    const ps = new Particles({ rng: R, ground: () => 0, sparks: [o.palette.at(-1), o.palette.at(-3), o.palette.at(-5)] });
    const L = new Lights();
    let t = 0, hit = false;
    const s = { o, C, R, D, ps, L, hex: (i) => o.palette[Math.round((i / 7) * (o.palette.length - 1))] };
    const c = make(s);
    return {
      update(dt) {
        const t0 = t;
        t += dt;
        if (!hit && t >= impact) { hit = true; c.hit?.(); }
        c.step?.(t, t0, dt);
        ps.update(dt); L.update(dt);
      },
      drawBack(p) { c.back?.(p, t); },
      draw(p) {
        p.fade = Math.min(p.fade, clamp((duration - t) / 0.18));
        c.draw(p, t);
        ps.draw(p); L.draw(p);
      },
    };
  },
});

// Tia lửa / linh quang nổ tại điểm trúng
const bung = (s, x, y, n = 36, v = 260) => {
  for (let i = 0; i < n; i++) {
    const a = s.R.range(0, TAU), sp = s.R.range(v * 0.3, v);
    s.ps.spawn(P.SPARK, x, y, Math.cos(a) * sp, Math.sin(a) * sp - 50, s.R.range(0.18, 0.5));
  }
  s.L.add(x, y, 56, s.hex(5), 0.8, 0.4);
};
const chop = (p, x, y, k, C, r = 16) => {
  if (k <= 0 || k >= 1) return;
  if (k < 0.3) flare(p, x, y, r * 1.6 * (1 - k), 1, [C[2], C[4], C[6]].map((c) => "#" + [c & 255, (c >> 8) & 255, (c >> 16) & 255].map((v) => v.toString(16).padStart(2, "0")).join("")));
  p.ring(x, y, r * 0.4 + r * 2 * ease.outQuart(k), 1.5, k < 0.4 ? WHITE : C[5], 1 - k);
};

// Trận văn dưới chân người ra chiêu (nửa sau nằm sau lưng)
const tran = (p, t, s, back) => {
  const k = bump(t, 0, 0.7);
  if (!k) return;
  const keep = back ? (a) => Math.sin(a) < 0 : (a) => Math.sin(a) >= 0;
  band(p, 0, 0, 30 * ease.outQuart(seg(t, 0, 0.2)), 0.22, 2, Math.min(1, k * 1.6), s.o.palette.slice(-4), keep);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * TAU + t * 3;
    if ((Math.sin(a) < 0) !== back) continue;
    const x = Math.cos(a) * 21, y = Math.sin(a) * 21 * 0.22;
    p.px(x, y, s.C[7]); p.px(x, y - 1, s.C[5]); p.glow(x, y, 5, s.C[5], 0.3 * k);
  }
};

// Thanh phi kiếm nhỏ, mũi ở (x,y), bay theo góc a
const kiem = (p, x, y, a, len, C, al = 1) => {
  const ux = Math.cos(a), uy = Math.sin(a), nx = -uy, ny = ux;
  const P2 = (u, v) => [x - ux * u + nx * v, y - uy * u + ny * v];
  p.poly([P2(0, 0), P2(7, -2.8), P2(len, -2.4), P2(len, 0)], C[6], al);
  p.poly([P2(0, 0), P2(7, 2.8), P2(len, 2.4), P2(len, 0)], C[4], al);
  p.line(...P2(1, 0), ...P2(len, 0), WHITE, al);
  p.line(...P2(len + 1, -5), ...P2(len + 1, 5), C[3], al); p.line(...P2(len + 2, -4), ...P2(len + 2, 4), C[5], al);
  p.line(...P2(len + 2, 0), ...P2(len + 7, 0), C[2], al);
  p.glowLine(x, y, ...P2(len, 0), 5, C[5], 0.28 * al);
};

// ───── Kim: Ngự kiếm thuật, ba phi kiếm tụ rồi phóng đi ─────
export const kim = hai("Kim Quang Ngự Kiếm", "three flying swords gather, shoot, cross-cut", PAL.gold, 1.25, 0.62, (s) => {
  const { C, D, R } = s;
  const K = [[-4, -66, 0.36], [14, -78, 0.43], [30, -60, 0.5]];
  return {
    hit() { bung(s, D, -32, 44, 300); },
    back(p, t) { tran(p, t, s, true); },
    draw(p, t) {
      tran(p, t, s, false);
      K.forEach(([x0, y0, ra], i) => {
        const tx = D + 6 - i * 4, ty = -42 + i * 10, den = ra + 0.14;
        if (t < 0.04 + i * 0.05) return;
        const app = ease.outQuart(seg(t, 0.04 + i * 0.05, 0.24 + i * 0.05));
        const a0 = Math.atan2(ty - y0, tx - x0);
        if (t < ra) {
          const bob = Math.sin(t * 14 + i * 2) * 1.5;
          kiem(p, x0 + 12, y0 + bob + (1 - app) * 18, lerp(-Math.PI / 2, a0, ease.inOutSine(seg(t, 0.22, ra))), 28, C, app);
          if (app < 1) sparkle(p, x0 + 12, y0 + (1 - app) * 18, 5 * (1 - app), WHITE, C[5]);
          return;
        }
        const u = ease.inQuad(seg(t, ra, den)), x = lerp(x0 + 12, tx, u), y = lerp(y0, ty, u);
        if (u < 1) {
          for (let g = 1; g <= 4; g++) p.glowLine(x, y, x - Math.cos(a0) * g * 16 * u, y - Math.sin(a0) * g * 16 * u, 4, C[4], 0.22 / g);
          for (let v = -1; v <= 1; v++) p.line(x - Math.cos(a0) * 24 - Math.sin(a0) * v * 3, y - Math.sin(a0) * 24 + Math.cos(a0) * v * 3, x - Math.cos(a0) * (24 + 50 * u) - Math.sin(a0) * v * 3, y - Math.sin(a0) * (24 + 50 * u) + Math.cos(a0) * v * 3, v ? C[3] : C[6], 0.7);
          kiem(p, x, y, a0, 28, C);
        } else if (t < 0.95) kiem(p, x, y, a0, 28, C, clamp((0.95 - t) / 0.25));
      });
      // hai đạo kiếm khí chém chéo
      for (const [d0, dir] of [[0.62, 1], [0.7, -1]]) {
        const k = seg(t, d0, d0 + 0.3);
        if (k <= 0 || k >= 1) continue;
        const e = ease.outExpo(Math.min(1, k * 2.5)), w = 4 * (1 - k);
        const x0 = D - 34, y0 = -32 - 30 * dir, x1 = x0 + 68 * e, y1 = y0 + 60 * dir * e;
        p.poly([[x0, y0], [(x0 + x1) / 2 + w, (y0 + y1) / 2 - w * dir], [x1, y1], [(x0 + x1) / 2 - w, (y0 + y1) / 2 + w * dir]], C[6], 1 - k * k);
        p.line(x0, y0, x1, y1, WHITE, 1 - k);
        p.glowLine(x0, y0, x1, y1, 9, C[4], 0.5 * (1 - k));
      }
      chop(p, D, -32, seg(t, 0.62, 0.95), C, 16);
    },
  };
});

// ───── Mộc: phi diệp xoáy rồi thanh đằng trồi lên quấn ─────
export const moc = hai("Thanh Diệp Phi Nhận", "a spiral of leaf blades, then vines burst up", PAL.leaf, 1.35, 0.6, (s) => {
  const { C, D, R } = s;
  const la = Array.from({ length: 26 }, (_, i) => ({ d: i * 0.012, ph: R.range(0, TAU), r: R.range(8, 24), h: R.range(-8, 8) }));
  const la1 = (p, x, y, a, al) => {
    const ux = Math.cos(a), uy = Math.sin(a);
    p.poly([[x + ux * 5, y + uy * 5], [x - uy * 2.4, y + ux * 2.4], [x - ux * 4, y - uy * 4], [x + uy * 2.4, y - ux * 2.4]], C[4], al);
    p.line(x - ux * 4, y - uy * 4, x + ux * 5, y + uy * 5, C[7], al);
  };
  return {
    hit() {
      bung(s, D, -32, 22, 200);
      for (let i = 0; i < 26; i++) s.ps.spawn(P.FLAKE, D + R.range(-14, 14), R.range(-56, -8), R.range(-90, 90), R.range(-100, 30), R.range(0.3, 0.75), s.hex(R.chance(0.4) ? 7 : 5), R.range(1, 2.4));
    },
    back(p, t) { tran(p, t, s, true); },
    draw(p, t) {
      tran(p, t, s, false);
      for (const l of la) {
        const u = seg(t, 0.08 + l.d, 0.5 + l.d);
        if (u <= 0 || u >= 1) continue;
        const at = (v) => { const e = ease.inQuad(v) * 0.7 + v * 0.3, a = l.ph + v * 11, r = l.r * (1 - v * 0.7);
          return [lerp(6, D, e) + Math.cos(a) * r * 0.6, -36 + l.h * (1 - e) + Math.sin(a) * r]; };
        const [x, y] = at(u), [px, py] = at(Math.max(0, u - 0.05));
        p.glowLine(px, py, x, y, 4, C[5], 0.3);
        p.line(px, py, x, y, C[3], 0.6);
        la1(p, x, y, l.ph + u * 26, 1);
      }
      const g = ease.outQuart(seg(t, 0.58, 0.78)), tan = 1 - seg(t, 1.05, 1.3);
      if (g > 0 && tan > 0) for (const [dx, h, ph] of [[-18, 48, 0], [16, 56, 3], [-5, 30, 1.5]]) {
        let px = D + dx, py = 0;
        for (let i = 1; i <= 18; i++) {
          const v = (i / 18) * g, x = D + dx * (1 - v * 0.75) + Math.sin(v * 8 + ph) * 7 * v, y = -h * v;
          p.beam(px, py, x, y, 4.5 * (1 - v) + 1.2, C[2], tan);
          p.line(px - 1, py, x - 1, y, C[5], tan);
          if (i % 5 === 0) la1(p, x + (ph ? 4 : -4), y, ph ? -0.6 : -2.5, tan);
          px = x; py = y;
        }
        p.glow(px, py, 9, C[6], 0.45 * tan);
      }
      chop(p, D, -32, seg(t, 0.6, 0.9), C, 14);
    },
  };
});

// ───── Thủy: Thủy Long ─────
export const thuy = hai("Thủy Long Ngâm", "a water dragon arcs across and crashes", PAL.water, 1.4, 0.66, (s) => {
  const { C, D, R } = s;
  const duong = (u) => [lerp(2, D, u), -36 - Math.sin(u * Math.PI) * 50 + Math.sin(u * TAU * 1.6) * 16 * (1 - u * 0.6)];
  const rong = (t) => (t < 0.16 ? 0 : ease.inOutSine(seg(t, 0.16, 0.66)));
  return {
    hit() {
      bung(s, D, -30, 24, 220);
      for (let i = 0; i < 40; i++) s.ps.spawn(P.GRIT, D + R.range(-10, 10), R.range(-36, -14), R.range(-130, 130), R.range(-260, -60), R.range(0.45, 0.9), s.hex(R.chance(0.4) ? 7 : 5), R.range(1, 2.5));
      for (let i = 0; i < 10; i++) s.ps.spawn(P.VAPOUR, D + R.range(-22, 22), R.range(-28, -4), R.range(-50, 50), R.range(-30, 0), R.range(0.4, 0.8), s.hex(6), R.range(5, 9));
    },
    step(t) {
      const u = rong(t);
      if (u > 0 && u < 1 && R.chance(0.35)) { const [x, y] = duong(u * R.range(0.5, 1)); s.ps.spawn(P.FLAKE, x, y + R.range(-6, 6), R.range(-30, 30), R.range(-20, 40), R.range(0.2, 0.5), s.hex(6), 1); }
    },
    back(p, t) { tran(p, t, s, true); },
    draw(p, t) {
      tran(p, t, s, false);
      const u = rong(t), duoi = seg(t, 0.62, 0.86);
      if (u > 0 && duoi < 1) {
        const N = 34;
        for (let i = N; i >= 1; i--) {
          const v = u - (i / N) * 0.52 * (1 - duoi);
          if (v < 0) continue;
          const [x, y] = duong(v), r = 8 * (1 - i / N) + 2;
          if (i % 4 === 2) p.tri(x - 4, y - r * 0.6, x + 2, y - r * 0.6, x - 6, y - r - 7, C[5], 1);
          p.circle(x, y, r, C[2]); p.circle(x - 0.5, y - 1, r * 0.76, C[3]); p.circle(x - 1, y - r * 0.38, r * 0.4, C[5]);
          if (i % 3 === 0) { p.px(x, y + r * 0.45, C[6]); p.px(x - 1, y - r * 0.7, C[7]); }
          if (i % 4 === 0) p.glow(x, y, r * 2.2, C[4], 0.22);
        }
        if (duoi < 0.5) {
          const [x, y] = duong(u), [bx, by] = duong(Math.max(0, u - 0.03)), a = Math.atan2(y - by, x - bx);
          const Q = (f, n) => [x + Math.cos(a) * f - Math.sin(a) * n, y + Math.sin(a) * f + Math.cos(a) * n];
          p.poly([Q(-6, -9), Q(5, -8), Q(17, -3), Q(17, -0.5), Q(3, 0), Q(-6, 2)], C[4]);
          p.poly([Q(-6, 2), Q(2, 2), Q(13, 8), Q(2, 10), Q(-6, 7)], C[3]);
          p.line(...Q(3, 0.5), ...Q(16, -0.5), WHITE); p.line(...Q(2, 2), ...Q(12, 7), C[6]);
          p.line(...Q(-3, -8), ...Q(-17, -17), C[7]); p.line(...Q(0, -8), ...Q(-10, -19), C[6]);
          p.line(...Q(13, -3), ...Q(8, -11), C[6]); p.line(...Q(8, -11), ...Q(-4, -13), C[5]);
          p.circle(...Q(4, -5), 1.8, WHITE); p.glow(...Q(4, -5), 8, WHITE, 0.6);
          p.glow(...Q(2, 0), 26, C[5], 0.3);
        }
      }
      chop(p, D, -30, seg(t, 0.66, 1.0), C, 18);
      const k = seg(t, 0.66, 1.15);
      if (k > 0 && k < 1) band(p, D, 0, 12 + 40 * ease.outQuart(k), 0.22, 3, 1 - k, s.o.palette.slice(-4));
    },
  };
});

// ───── Hỏa: Hỏa Liên ─────
export const hoa = hai("Phần Thiên Hỏa Liên", "a spinning fire lotus flies and blooms", PAL.fire, 1.45, 0.62, (s) => {
  const { C, D, R } = s;
  // hoa sen lửa nhìn nghiêng: cánh sau thẫm, cánh trước sáng, xoay quanh trục đứng
  const sen = (p, x, y, k, rot, al) => {
    p.glow(x, y - 6 * k, 28 * k, C[4], 0.45 * al);
    const tang = (n, len, w, xoe, pha, mau) => {
      for (let i = 0; i < n; i++) {
        const q = ((i + 0.5) / n + pha) % 1, a = -Math.PI / 2 + (q - 0.5) * xoe;
        const l = len * k * (0.75 + 0.25 * Math.sin(q * Math.PI)), ww = w * k * (0.35 + 0.65 * Math.sin(q * Math.PI));
        const bx = x + (q - 0.5) * 8 * k;
        const Q = (f, m) => [bx + Math.cos(a) * f - Math.sin(a) * m, y + Math.sin(a) * f + Math.cos(a) * m];
        p.poly([Q(0, 0), Q(l * 0.45, -ww), Q(l * 0.8, -ww * 0.5), Q(l, 0), Q(l * 0.8, ww * 0.5), Q(l * 0.45, ww)], C[mau], al);
        p.poly([Q(1, 0), Q(l * 0.45, -ww * 0.55), Q(l * 0.8, 0), Q(l * 0.45, ww * 0.55)], C[mau + 2], al);
        p.line(...Q(2, 0), ...Q(l * 0.7, 0), C[7], al);
        p.px(...Q(l, 0), WHITE);
      }
    };
    tang(6, 24, 5, 2.9, (rot * 0.13) % 1, 2);
    tang(5, 17, 4.5, 3.6, (rot * 0.13 + 0.5) % 1, 3);
    p.ellipse(x, y, 8 * k, 2.5 * k, C[6], al); p.ellipse(x, y - 3 * k, 3.5 * k, 3.5 * k, WHITE, al);
    p.glow(x, y - 4 * k, 12 * k, WHITE, 0.55 * al);
  };
  const lua = (x, y, vx, vy, n) => { for (let i = 0; i < n; i++) s.ps.spawn(P.FIRE, x + R.range(-4, 4), y + R.range(-4, 4), vx + R.range(-30, 30), vy + R.range(-30, 30), R.range(0.18, 0.4), 0, R.range(1.2, 2.6)); };
  return {
    hit() {
      bung(s, D, -32, 40, 280);
      for (let i = 0; i < 26; i++) { const a = R.range(0, TAU), v = R.range(40, 190); s.ps.spawn(P.FIRE, D, -30, Math.cos(a) * v, Math.sin(a) * v * 0.7 - 20, R.range(0.25, 0.6), 0, R.range(2, 4), 0, R.chance(0.4) ? 1 : 0); }
      for (let i = 0; i < 16; i++) s.ps.spawn(P.EMBER, D + R.range(-20, 20), R.range(-40, -6), R.range(-30, 30), R.range(-60, -10), R.range(0.4, 0.8), s.hex(6), 1);
    },
    step(t) { if (t > 0.3 && t < 0.62) { const u = ease.inQuad(seg(t, 0.3, 0.62)); lua(lerp(22, D, u), -44 - Math.sin(u * Math.PI) * 26 + u * 12, -60, 0, R.chance(0.5) ? 1 : 0); } },
    back(p, t) { tran(p, t, s, true); },
    draw(p, t) {
      tran(p, t, s, false);
      if (t > 0.04 && t < 0.62) {
        const lon = ease.outBack(seg(t, 0.04, 0.3)), u = ease.inQuad(seg(t, 0.3, 0.62));
        const x = lerp(22, D, u), y = -44 - Math.sin(u * Math.PI) * 26 + u * 12;
        sen(p, x, y + 6, lon, t * 7, 1);
      }
      const k = seg(t, 0.62, 1.25);
      if (k > 0 && k < 1) {
        const e = ease.outExpo(Math.min(1, k * 1.8)), al = 1 - seg(k, 0.5, 1);
        p.glow(D, -32, 66, C[4], 0.5 * al);
        sen(p, D, -8, 0.8 + 1.9 * e, k * 3, al);
        if (k < 0.3) p.circle(D, -32, 14 * (1 - k * 2), WHITE);
        band(p, D, 0, 10 + 40 * e, 0.22, 3, al, s.o.palette.slice(-4));
      }
    },
  };
});

// ───── Thổ: Phiên Thiên Ấn giáng xuống ─────
export const tho = hai("Phiên Thiên Ấn", "a giant seal slams down from the sky", PAL.earth, 1.55, 0.66, (s) => {
  const { C, D, R } = s;
  const G = fit(PAL.gold, 8);
  const an = (p, x, y, al) => { // y = đáy ấn
    const Q = (l, t2, w, h, c) => p.rect(x + l, y + t2, w, h, c, al);
    Q(-27, -26, 54, 26, C[1]); Q(-26, -25, 52, 24, C[3]); Q(-26, -25, 52, 3, C[6]); Q(-26, -25, 3, 24, C[5]); Q(20, -22, 6, 21, C[2]); Q(-26, -4, 52, 3, C[2]);
    Q(-18, -38, 36, 12, C[1]); Q(-17, -37, 34, 11, C[4]); Q(-17, -37, 34, 2, C[6]); Q(9, -35, 8, 9, C[3]);
    p.circle(x, y - 45, 9, C[1], al); p.circle(x, y - 45, 8, C[4], al); p.circle(x - 2, y - 48, 4, C[6], al);
    for (const [dx, w] of [[-18, 9], [-4, 9], [10, 9]]) { // phù văn phát sáng
      Q(dx, -18, w, 1, G[6]); Q(dx + 4, -18, 1, 11, G[6]); Q(dx, -13, w, 1, G[5]); Q(dx + 1, -8, w - 2, 1, G[6]);
      p.glow(x + dx + 4, y - 13, 9, G[4], 0.3 * al);
    }
  };
  return {
    hit() {
      s.L.add(D, -8, 70, s.hex(6), 0.7, 0.4);
      for (let i = 0; i < 42; i++) s.ps.spawn(P.GRIT, D + R.range(-30, 30), R.range(-8, -1), R.range(-170, 170), R.range(-270, -40), R.range(0.5, 1), s.hex(R.int ? R.int(3, 6) : 4), R.range(1, 3));
      for (let i = 0; i < 18; i++) { const d = i % 2 ? 1 : -1; s.ps.spawn(P.DUST, D + d * R.range(14, 34), R.range(-8, -1), d * R.range(40, 150), R.range(-25, 0), R.range(0.4, 0.85), s.hex(5), R.range(4, 8)); }
      for (let i = 0; i < 20; i++) s.ps.spawn(P.SPARK, D + R.range(-28, 28), -2, R.range(-240, 240), R.range(-200, -20), R.range(0.2, 0.45));
    },
    back(p, t) {
      tran(p, t, s, true);
      const k = seg(t, 0.08, 0.66), al = k * (1 - seg(t, 1.0, 1.4));
      if (al > 0) band(p, D, 0, 16 + 24 * k, 0.22, 2.5, al, PAL.gold.slice(-4), (a) => Math.sin(a) < 0);
    },
    draw(p, t) {
      tran(p, t, s, false);
      const al = seg(t, 0.08, 0.66) * (1 - seg(t, 1.0, 1.4));
      if (al > 0) band(p, D, 0, 16 + 24 * al, 0.22, 2.5, al, PAL.gold.slice(-4), (a) => Math.sin(a) >= 0);
      if (t > 0.16 && t < 1.25) {
        const hien = ease.outBack(seg(t, 0.16, 0.36)), roi = ease.inCubic(seg(t, 0.46, 0.66));
        const y = lerp(-76 - (1 - hien) * 20, 0, roi) + (t < 0.46 ? Math.sin(t * 20) : 0);
        if (roi > 0 && roi < 1) for (let i = -2; i <= 2; i++) p.line(D + i * 11, y - 56, D + i * 11, y - 56 - 45 * roi, C[5], 0.65);
        p.glow(D, y - 18, 46, G[4], 0.35 * (1 - seg(t, 0.95, 1.25)));
        an(p, D, y, Math.min(seg(t, 0.16, 0.26), 1 - seg(t, 1.0, 1.25)));
      }
      const c = seg(t, 0.66, 1.35);
      if (c > 0 && c < 1) {
        const a = 1 - seg(c, 0.5, 1);
        for (let i = 0; i < 7; i++) {
          const g = (i / 7) * TAU + 0.4, pts = bolt(new Rng(i + 9), D, 1, D + Math.cos(g) * 56, 1 + Math.sin(g) * 12, { jag: 0.2, depth: 3 });
          p.polyline(pts, C[0], a); if (c < 0.3) p.polyline(pts, G[5], 1 - c * 3);
        }
        if (c < 0.6) band(p, D, 0, 24 + 60 * ease.outQuart(c / 0.6), 0.2, 4, 1 - c / 0.6, s.o.palette.slice(-4));
      }
    },
  };
});

// ───── Lôi: trận văn trên trời, thiên lôi giáng ─────
export const loi = hai("Cửu Thiên Lôi Kiếp", "a talisman array opens and lightning strikes", PAL.electric, 1.4, 0.55, (s) => {
  const { C, D, R } = s;
  const set = (p, t, t0, x0, seed, dam) => {
    const k = seg(t, t0, t0 + 0.22);
    if (k <= 0 || k >= 1) return;
    const rr = new Rng(seed + Math.floor(t * 24)), pts = bolt(rr, x0, -110, D + (x0 - D) * 0.25, -2, { jag: 0.2, depth: 5 });
    const al = 1 - seg(k, 0.5, 1);
    for (let i = 1; i < pts.length; i++) {
      p.beam(...pts[i - 1], ...pts[i], dam * (1 - k * 0.6) + 1.5, C[4], al);
      p.glowLine(...pts[i - 1], ...pts[i], 10, C[3], 0.3 * al);
    }
    p.polyline(pts, WHITE, al);
    if (dam > 2) for (let i = 1; i < pts.length; i++) p.line(pts[i - 1][0] + 1, pts[i - 1][1], pts[i][0] + 1, pts[i][1], WHITE, al);
    for (const f of forks(rr, pts, { count: 4, len: 30 })) p.polyline(f, C[5], al);
  };
  const no = () => { bung(s, D, -6, 26, 260); };
  return {
    hit: no,
    step(t, t0) { if (t0 < 0.74 && t >= 0.74) no(); },
    back(p, t) { tran(p, t, s, true); },
    draw(p, t) {
      tran(p, t, s, false);
      const k = bump(t, 0.05, 1.15);
      if (k) {
        const al = Math.min(1, k * 2), r = 36 * ease.outBack(seg(t, 0.05, 0.4)), y = -112;
        band(p, D, y, r, 0.28, 2.5, al, s.o.palette.slice(-4));
        band(p, D, y, r * 0.62, 0.28, 1.5, al, s.o.palette.slice(-4));
        for (let i = 0; i < 8; i++) {
          const a = (i / 8) * TAU + t * 2.5, x = D + Math.cos(a) * r * 0.82, yy = y + Math.sin(a) * r * 0.82 * 0.28;
          p.rect(x - 1, yy - 2, 2, 4, i % 2 ? C[7] : C[5], al); p.glow(x, yy, 6, C[4], 0.3 * al);
        }
        p.glow(D, y, 46, C[3], 0.45 * al);
        if (t < 0.55) for (let i = 0; i < 3; i++) { const rr = new Rng(i * 7 + Math.floor(t * 16)), a = rr.range(0, TAU); p.polyline(bolt(rr, D, y, D + Math.cos(a) * r, y + Math.sin(a) * r * 0.28, { jag: 0.35, depth: 3 }), C[6], al); }
      }
      set(p, t, 0.42, D - 26, 11, 1.5);
      set(p, t, 0.55, D + 4, 23, 5);
      set(p, t, 0.74, D + 24, 41, 3);
      if ((t > 0.55 && t < 0.62) || (t > 0.74 && t < 0.79)) { p.circle(D, -4, 14, WHITE); p.glow(D, -10, 80, C[4], 0.8); }
      const c = seg(t, 0.55, 1.1);
      if (c > 0 && c < 1) band(p, D, 0, 14 + 46 * ease.outQuart(c), 0.22, 3, 1 - c, s.o.palette.slice(-4));
      chop(p, D, -28, seg(t, 0.55, 0.85), C, 16);
    },
  };
});

// ───── Băng: gai băng mọc dọc sàn tới mục tiêu ─────
export const bang = hai("Huyền Băng Liên Thứ", "ice spikes race along the floor and encase the target", PAL.ice, 1.6, 0.6, (s) => {
  const { C, D, R } = s;
  const gai = Array.from({ length: 9 }, (_, i) => ({ x: lerp(30, D - 34, i / 8), h: 10 + i * 3 + R.range(-3, 3), l: R.range(-3, 7), t: 0.14 + i * 0.047 }));
  const lon = [[-22, 38, -12], [20, 44, 14], [-9, 62, -5], [8, 52, 6], [0, 30, 1], [-32, 20, -10], [32, 24, 11]];
  const vo = (x, y, n) => { for (let i = 0; i < n; i++) s.ps.spawn(P.GRIT, x + R.range(-6, 6), y + R.range(-8, 4), R.range(-90, 90), R.range(-170, -30), R.range(0.35, 0.8), s.hex(R.chance(0.5) ? 7 : 5), R.range(1, 2.6)); };
  return {
    hit() { bung(s, D, -30, 26, 230); vo(D, -10, 16); for (let i = 0; i < 9; i++) s.ps.spawn(P.VAPOUR, D + R.range(-30, 30), R.range(-8, 0), R.range(-40, 40), R.range(-14, 0), R.range(0.6, 1), s.hex(6), R.range(5, 9)); },
    step(t, t0) { for (const g of gai) if (t0 < g.t && t >= g.t) vo(g.x, -4, 3); if (t0 < 1.25 && t >= 1.25) vo(D, -30, 30); },
    back(p, t) {
      tran(p, t, s, true);
      if (t > 0.6 && t < 1.27) for (const [dx, h, l] of lon.slice(2, 4)) crystal(p, D + dx, -2, h * ease.outBack(seg(t, 0.6, 0.72)), 13, l, s.o.palette.slice(-7), { white: t < 0.66 });
    },
    draw(p, t) {
      tran(p, t, s, false);
      for (const g of gai) {
        const a = 1 - seg(t, g.t + 0.5, g.t + 0.8);
        if (t > g.t && a > 0) crystal(p, g.x, 1, g.h * ease.outBack(seg(t, g.t, g.t + 0.1)), 8, g.l, s.o.palette.slice(-7), { white: t < g.t + 0.06, a });
      }
      if (t > 0.6 && t < 1.27) {
        lon.forEach(([dx, h, l], i) => { if (i === 2 || i === 3) return;
          crystal(p, D + dx, 3, h * ease.outBack(seg(t, 0.6 + i * 0.01, 0.74 + i * 0.01)), 11, l, s.o.palette.slice(-7), { white: t < 0.66, glint: seg(t, 0.8, 1.15), a: 0.95 }); });
        p.glow(D, -24, 52, C[4], 0.35);
      }
      chop(p, D, -30, seg(t, 0.6, 0.9), C, 18);
      chop(p, D, -30, seg(t, 1.25, 1.55), C, 14);
    },
  };
});

// ───── Phong: phong nhận liên hoàn ─────
export const phong = hai("Thanh Phong Liên Nhận", "three crescent wind blades", PAL.heal, 1.2, 0.52, (s) => {
  const { C, D, R } = s;
  const luoi = [[0.14, -44, 24], [0.24, -24, 20], [0.34, -36, 30]];
  return {
    hit() { bung(s, D, -34, 22, 220); },
    step(t, t0) {
      for (const [t1] of luoi.slice(1)) if (t0 < t1 + 0.26 && t >= t1 + 0.26) bung(s, D, -34, 14, 240);
      if (t > 0.14 && t < 0.7 && R.chance(0.3)) s.ps.spawn(P.FLAKE, R.range(20, D), R.range(-60, -6), R.range(100, 220), R.range(-20, 20), R.range(0.2, 0.4), s.hex(6), 1);
    },
    back(p, t) { tran(p, t, s, true); },
    draw(p, t) {
      tran(p, t, s, false);
      for (const [t0, y, r] of luoi) {
        const u = seg(t, t0, t0 + 0.26);
        if (u <= 0) continue;
        if (u < 1) {
          const x = lerp(8, D, ease.inQuad(u) * 0.6 + u * 0.4);
          p.glow(x, y, r * 1.6, C[4], 0.3);
          for (let g = 3; g >= 0; g--) p.arc(x - r - g * 13, y, r, (v) => Math.sin(v * Math.PI) * (7 - g * 1.6), -1.15, 1.15, g ? C[5 - g] : C[5], g ? 0.6 - g * 0.12 : 1);
          p.arc(x - r, y, r + 0.5, (v) => Math.sin(v * Math.PI) * 2.5, -1.05, 1.05, WHITE);
          for (const d of [-1, 1]) p.line(x - r, y + d * r * 0.9, x - r - 40 * u, y + d * r * 0.9, C[5], 0.6);
        } else {
          const k = seg(t, t0 + 0.26, t0 + 0.55);
          if (k < 1) { const e = ease.outExpo(k), dir = y < -30 ? 1 : -1; p.line(D - 26 * e, y + 20 * dir * e, D + 26 * e, y - 20 * dir * e, k < 0.3 ? WHITE : C[5], 1 - k); p.glowLine(D - 26 * e, y + 20 * dir * e, D + 26 * e, y - 20 * dir * e, 7, C[4], 0.45 * (1 - k)); }
        }
      }
      chop(p, D, -32, seg(t, 0.6, 0.9), C, 14);
    },
  };
});

// ───── Vô hệ (và Quang, Ám): Chưởng ấn khổng lồ ─────
export const chuong = hai("Đại Thủ Ấn", "a giant palm of qi flies and slams", PAL.metal, 1.25, 0.6, (s) => {
  const { C, D, R } = s;
  const tay = (p, x, y, k, al) => {
    const c = (col, sh) => { const B = (x0, y0, x1, y1, w) => p.beam(x + x0 * k + sh, y + y0 * k + sh, x + x1 * k + sh, y + y1 * k + sh, w * k, col, al);
      p.ellipse(x + sh, y + 4 * k + sh, 11 * k, 14 * k, col, al);
      B(-2, -6, 6, -24, 7); B(4, -3, 17, -16, 7); B(6, 4, 22, -4, 7); B(6, 11, 19, 8, 6); B(-6, 6, -14, -10, 7); };
    c(C[2], 1.5); c(C[4], 0); 
    p.ellipse(x - 1, y + 3 * k, 7 * k, 9 * k, C[5], al);
    p.ring(x, y + 4 * k, 6 * k, 1, C[7], al); p.ring(x, y + 4 * k, 2.5 * k, 1, WHITE, al);
    p.glow(x, y, 34 * k, C[5], 0.4 * al);
  };
  return {
    hit() { bung(s, D, -32, 38, 270); },
    back(p, t) { tran(p, t, s, true); },
    draw(p, t) {
      tran(p, t, s, false);
      if (t > 0.08 && t < 0.95) {
        const hien = ease.outBack(seg(t, 0.08, 0.3)), u = ease.inCubic(seg(t, 0.34, 0.6));
        const x = lerp(20, D - 6, u), k = 0.5 * hien + u * 0.9, al = 1 - seg(t, 0.72, 0.95);
        if (u > 0 && u < 1) for (let g = 1; g <= 3; g++) tay(p, x - g * 20 * u, -36, k * (1 - g * 0.1), 0.3 / g);
        tay(p, x, -36, k, al);
      }
      chop(p, D, -32, seg(t, 0.6, 0.95), C, 22);
      const c = seg(t, 0.6, 1.1);
      if (c > 0 && c < 1) { p.ellipse(D + 4, -32, 1, 1, C[6]); band(p, D, 0, 12 + 40 * ease.outQuart(c), 0.22, 3, 1 - c, s.o.palette.slice(-4)); }
    },
  };
});

// ───── Chí mạng: Vạn Kiếm Quy Tông (đổi màu theo hệ người ra chiêu) ─────
export const van_kiem = hai("Vạn Kiếm Quy Tông", "a rain of swords, then one colossal blade", PAL.gold, 1.9, 0.98, (s) => {
  const { C, D, R } = s;
  const mua = Array.from({ length: 30 }, (_, i) => ({ t: 0.3 + i * 0.018 + R.range(0, 0.03), x: D + R.range(-42, 42), h: R.range(-6, 2), x0: R.range(-6, 46), y0: R.range(-126, -66) }));
  return {
    hit() {
      bung(s, D, -20, 60, 340);
      for (let i = 0; i < 24; i++) s.ps.spawn(P.GRIT, D + R.range(-20, 20), -4, R.range(-180, 180), R.range(-290, -60), R.range(0.5, 0.9), s.hex(5), R.range(1, 2.6));
    },
    step(t, t0) { for (const m of mua) if (t0 < m.t + 0.2 && t >= m.t + 0.2) for (let i = 0; i < 3; i++) s.ps.spawn(P.SPARK, m.x, -3, R.range(-90, 90), R.range(-150, -40), R.range(0.15, 0.3)); },
    back(p, t) {
      tran(p, t, s, true);
      const a = bump(t, 0.05, 1.3);
      if (a) { const r = 44 * ease.outBack(seg(t, 0.05, 0.35)); // kiếm trận sau lưng
        p.glow(0, -44, 60, C[3], 0.35 * a);
        for (let i = 0; i < 12; i++) { const g = (i / 12) * TAU + t * 3; kiem(p, Math.cos(g) * r, -44 + Math.sin(g) * r, g, 12, C, Math.min(1, a * 2) * (1 - seg(t, 0.6, 0.85))); }
        p.ring(0, -44, r - 14, 1, C[5], a); p.ring(0, -44, r + 4, 1, C[4], a); }
    },
    draw(p, t) {
      tran(p, t, s, false);
      for (const m of mua) {
        const u = seg(t, m.t, m.t + 0.2);
        if (u <= 0) continue;
        const sx = m.x - 46, sy = -138, x = lerp(sx, m.x, ease.inQuad(u)), y = lerp(sy, m.h, ease.inQuad(u)), a = Math.atan2(m.h - sy, m.x - sx);
        if (u < 1) { p.line(x - Math.cos(a) * 26, y - Math.sin(a) * 26, x - Math.cos(a) * 52, y - Math.sin(a) * 52, C[5], 0.6); kiem(p, x, y, a, 14, C); }
        else { const al = 1 - seg(t, 1.15, 1.45); if (al > 0) kiem(p, x, y, a, 14, C, al); }
      }
      // cự kiếm
      if (t > 0.62 && t < 1.6) {
        const u = ease.inCubic(seg(t, 0.84, 0.98)), al = Math.min(seg(t, 0.62, 0.74), 1 - seg(t, 1.3, 1.6));
        const y = lerp(-58, 3, u) + (u === 0 ? (1 - ease.outQuart(seg(t, 0.62, 0.8))) * -30 : 0);
        const Q = (dx, dy) => [D + dx, y + dy];
        p.glow(D, y - 30, 58, C[4], 0.45 * al);
        p.poly([Q(0, 0), Q(-9, -16), Q(-8, -74), Q(0, -74)], C[5], al);
        p.poly([Q(0, 0), Q(9, -16), Q(8, -74), Q(0, -74)], C[3], al);
        p.line(...Q(-8, -16), ...Q(-8, -72), C[6], al); p.line(...Q(0, -3), ...Q(0, -73), WHITE, al); p.line(...Q(1, -8), ...Q(1, -73), C[7], al);
        p.poly([Q(-18, -73), Q(18, -73), Q(12, -80), Q(-12, -80)], C[4], al); p.line(...Q(-18, -74), ...Q(18, -74), C[7], al);
        p.rect(D - 3, y - 96, 6, 16, C[2], al); p.circle(D, y - 99, 5, C[5], al); p.circle(D, y - 99, 2, WHITE, al);
      }
      const k = seg(t, 0.98, 1.75);
      if (k > 0 && k < 1) {
        if (k < 0.1) { p.circle(D, -10, 30 * (1 - k * 5), WHITE); }
        p.glow(D, -24, 100, C[4], 0.8 * (1 - k));
        const w = 16 * (1 - seg(k, 0, 0.6));
        if (w > 0.5) { p.rect(D - w, -140, w * 2, 140, C[5], 0.55); p.rect(D - w * 0.45, -140, w * 0.9, 140, WHITE, 0.85); }
        for (const [d0, sp] of [[0, 90], [0.12, 60]]) { const c = seg(k, d0, d0 + 0.6); if (c > 0 && c < 1) band(p, D, 0, 14 + sp * ease.outQuart(c), 0.2, 5, 1 - c, s.o.palette.slice(-4)); }
      }
      chop(p, D, -26, seg(t, 0.98, 1.35), C, 30);
    },
  };
});

// ───── Giao thủ nhanh: một đạo linh quang chém vào mục tiêu ─────
export const chem = hai("Giao Thủ", "a quick qi slash on the target", PAL.ice, 0.55, 0.08, (s) => {
  const { C, D, R } = s;
  const dir = s.o.seed % 2 ? 1 : -1, cao = -38 + (s.o.seed % 5) * 4;
  return {
    hit() { bung(s, D, cao, 12, 190); },
    draw(p, t) {
      const k = seg(t, 0, 0.3);
      if (k >= 1) return;
      const e = ease.outExpo(Math.min(1, k * 2)), a0 = dir > 0 ? -2.3 : 2.3, a1 = a0 + dir * 3.6 * e;
      const w = (u) => Math.sin(u * Math.PI) * 15 * (1 - k);
      p.glow(D, cao, 48, C[4], 0.6 * (1 - k));
      p.arc(D - 12, cao, 36, w, Math.min(a0, a1), Math.max(a0, a1), C[4], 1 - k * k);
      p.arc(D - 12, cao, 37, (u) => w(u) * 0.65, Math.min(a0, a1), Math.max(a0, a1), C[6], 1 - k * k);
      p.arc(D - 12, cao, 38, (u) => w(u) * 0.3, Math.min(a0, a1), Math.max(a0, a1), WHITE, 1 - k);
      for (const d of [-7, 8]) p.line(D - 44 * (1 - k), cao + d, D - 4, cao + d * 0.6, C[5], 1 - k);
      chop(p, D, cao, seg(t, 0.08, 0.34), C, 14);
    },
  };
});

// ───── Thắng trận: kim quang trụ ─────
export const thang = hai("Kim Quang", "a pillar of light over the winner", PAL.gold, 1.8, 0.1, (s) => {
  const { C, R } = s;
  return {
    step(t) {
      if (t < 1.2 && R.chance(0.35)) s.ps.spawn(P.EMBER, R.range(-24, 24), R.range(-20, 0), R.range(-10, 10), R.range(-70, -25), R.range(0.4, 0.9), s.hex(6), 1);
      if (t < 1.1 && R.chance(0.06)) s.ps.spawn(P.STAR, R.range(-30, 30), R.range(-90, -10), 0, -8, R.range(0.3, 0.6), s.hex(6), 2);
    },
    back(p, t) {
      const a = bump(t, 0, 1.8), w = 20 * ease.outBack(seg(t, 0, 0.35));
      if (!a) return;
      p.glow(0, -46, 66, C[4], 0.6 * a);
      p.rect(-w, -170, w * 2, 170, C[4], 0.3 * a); p.rect(-w * 0.5, -170, w, 170, C[6], 0.4 * a);
      band(p, 0, 0, w * 1.8, 0.22, 3, Math.min(1, a * 1.5), s.o.palette.slice(-4));
    },
    draw() {},
  };
});

export const CHIEU = { kim, moc, thuy, hoa, tho, loi, bang, phong, chuong, van_kiem, chem, thang };
