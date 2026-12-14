// Hiệu ứng riêng của Động Phủ, viết bằng bộ công cụ pixelfx.
import { cycle, stream, sparkle, ease, smooth, clamp, TAU, WHITE } from "../../core/index.js";
import { floorRing, mote, streak } from "../arcane/_lib.js";

// Linh khí xoáy từ xung quanh vào đan điền (gốc toạ độ = đan điền), lặp liền mạch.
export const tuKhi = {
  meta: { duration: 4, loop: true, options: { palette: null, seed: 3 } },
  draw(p, t, o) {
    const C = o.palette;
    cycle(t, 4, 30, o.seed, (g) => g.range(1.3, 2.2), (age, life, r) => {
      const q = age / life, a0 = r.range(0, TAU), R = r.range(48, 82);
      const at = (u) => { const d = R * (1 - ease.inQuad(u)) + 3, a = a0 + u * 2.2; return [Math.cos(a) * d, Math.sin(a) * d * 0.6]; };
      const [x, y] = at(q), [nx, ny] = at(Math.min(1, q + 0.03));
      mote(p, x, y, (nx - x) * 40, (ny - y) * 40, r.chance(0.3) ? C[6] : C[5], r.range(0.7, 1.2), smooth(0, 0.25, q), 0.2);
    });
  },
};

// Vừa hấp thụ: linh khí tuôn dồn dập thành vệt rồi tắt dần.
export const bung = {
  meta: { duration: 2.4, loop: false, options: { palette: null, seed: 11 } },
  draw(p, t, o) {
    const C = o.palette;
    stream(t, 0, 1.6, 85, o.seed, (g) => g.range(0.45, 0.75), (age, life, r) => {
      const q = age / life, a = r.range(0, TAU), R = r.range(60, 96), d = R * (1 - ease.inQuad(q)) + 2;
      const x = Math.cos(a) * d, y = Math.sin(a) * d * 0.6, v = 90 + 220 * q;
      streak(p, x, y, -Math.cos(a) * v, -Math.sin(a) * v * 0.6, r.chance(0.35) ? C[6] : C[5], Math.min(1, q * 4), 9, 0.25);
    });
    p.glow(0, 0, 22, C[5], 0.5 * Math.sin(Math.PI * clamp(t / 2.4)));
  },
};

// Vòng trận ngoài khi đang bày trận pháp (gốc = tâm bệ đá): vạch xoay và 8 trụ trận.
export const tranNgoai = {
  meta: { duration: 8, loop: true, options: { palette: null } },
  drawBack(p, t, o) { ve(p, t, o.palette, true); },
  draw(p, t, o) { ve(p, t, o.palette, false); },
};
function ve(p, t, C, sau) {
  const spin = -(t / 8) * (TAU / 4), R = 66, SY = 0.25;
  const giu = (a) => (Math.sin(a) < 0) === sau;
  floorRing(p, 0, 0, R + 3, SY, (a) => (Math.floor(((a - spin) * 40) / TAU) % 2 ? C[5] : C[3]), 1, giu);
  floorRing(p, 0, 0, R - 2, SY, C[4], 1, giu);
  for (let i = 0; i < 8; i++) {
    const a = spin + (i * TAU) / 8;
    if (!giu(a)) continue;
    const x = Math.cos(a) * (R + 1), y = Math.sin(a) * (R + 1) * SY, h = 6 + Math.round(2 * Math.sin((t / 8) * TAU * 6 + i));
    p.line(x, y, x, y - h, C[4]);
    p.line(x + 1, y, x + 1, y - h, C[2]);
    sparkle(p, x, y - h - 2, 2, C[6], C[5], 0.3);
  }
}

// Lên tầng (gốc = tâm bệ đá): ba vòng sáng nâng dần quanh người, tia vàng bay lên, lấp lánh trên đầu.
export const lenTang = {
  meta: { duration: 2.6, loop: false, options: { palette: null, seed: 7 } },
  drawBack(p, t, o) { len(p, t, o, true); },
  draw(p, t, o) { len(p, t, o, false); },
};
function len(p, t, o, sau) {
  const C = o.palette, giu = (a) => (Math.sin(a) < 0) === sau;
  for (let i = 0; i < 3; i++) {
    const q = (t - i * 0.28) / 1.3;
    if (q < 0 || q > 1) continue;
    const y = -ease.outQuad(q) * 58, r = 36 - 14 * q, a = 1 - smooth(0.65, 1, q);
    floorRing(p, 0, y, r, 0.28, C[5], a, giu);
    floorRing(p, 0, y + 1, r, 0.28, C[3], a, giu);
  }
  stream(t, 0, 1.6, 30, o.seed, (g) => g.range(0.6, 1), (age, life, r) => {
    const g0 = r.range(0, TAU);
    if (!giu(g0)) return;
    const q = age / life, x = Math.cos(g0) * r.range(16, 40), y = Math.sin(g0) * 8 - ease.outQuad(q) * r.range(30, 70);
    mote(p, x, y, 0, -90 * (1 - q) - 20, r.chance(0.25) ? WHITE : C[5], 1, 1 - smooth(0.6, 1, q), 0.3);
  });
  if (sau) return;
  for (const [x, y, t0] of [[-22, -60, 0.8], [20, -68, 1.15], [2, -80, 1.45], [28, -44, 1.7]]) {
    const q = (t - t0) / 0.6;
    if (q > 0 && q < 1) sparkle(p, x, y, 2 + 5 * Math.sin(Math.PI * q), C[5], C[3], 0.3);
  }
}
