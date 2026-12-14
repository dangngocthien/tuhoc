// Hiệu ứng riêng của Kho Đồ, viết bằng bộ công cụ pixelfx.
import { cycle, stream, sparkle, ease, smooth, TAU, WHITE } from "../../core/index.js";
import { floorRing, mote } from "../arcane/_lib.js";

// Hào quang quanh một món lơ lửng (gốc = tâm món), lặp liền mạch.
// o.n = bậc phẩm 0..3: càng cao càng nhiều hạt quay và quầng sáng lớn.
export const haoQuang = {
  meta: { duration: 4, loop: true, options: { palette: null, seed: 5, n: 0 } },
  draw(p, t, o) {
    const C = o.palette, n = o.n;
    p.glow(0, 0, 15 + n * 4, C[5], 0.3 + 0.07 * n + 0.05 * Math.sin((t / 4) * TAU * 2));
    // hạt quay quanh theo quỹ đạo nghiêng, nửa sau mờ hơn
    const so = 3 + n * 2;
    for (let i = 0; i < so; i++) {
      const a = (t / 4) * TAU * (i % 2 ? -1 : 1) + (i * TAU) / so;
      const x = Math.cos(a) * (13 + n * 2), y = Math.sin(a) * (6 + n) - 1;
      mote(p, x, y, 0, 0, i % 3 ? C[5] : C[6], 1, Math.sin(a) > 0 ? 1 : 0.5, 0.3);
    }
    // linh khí nhỏ bốc lên từ dưới món rồi tan
    cycle(t, 4, 5 + n * 3, o.seed, (g) => g.range(1.2, 2), (age, life, r) => {
      const q = age / life, x = r.range(-9, 9) + Math.sin(q * 5 + r.range(0, TAU)) * 2;
      mote(p, x, 10 - ease.outQuad(q) * r.range(22, 34), 0, -12, r.chance(0.25) ? WHITE : C[5], 1, 1 - smooth(0.5, 1, q), 0.25);
    });
  },
};

// Món vừa đeo tới chỗ: vòng sáng dưới món nở ra, tia bắn lên, lấp lánh (gốc = tâm món).
export const bayToi = {
  meta: { duration: 1.1, loop: false, options: { palette: null, seed: 9 } },
  draw(p, t, o) {
    const C = o.palette, q = t / 1.1;
    const r = 6 + ease.outQuad(q) * 26, a = 1 - smooth(0.3, 1, q);
    floorRing(p, 0, 4, r, 0.4, C[5], a);
    floorRing(p, 0, 5, r - 2, 0.4, C[3], a * 0.8);
    p.glow(0, 0, 20, C[6], 0.6 * (1 - q));
    stream(t, 0, 0.35, 40, o.seed, (g) => g.range(0.4, 0.8), (age, life, rr) => {
      const u = age / life, g0 = rr.range(0, TAU), d = rr.range(6, 22) * ease.outQuad(u);
      mote(p, Math.cos(g0) * d, Math.sin(g0) * d * 0.7 - u * 10, 0, 0, rr.chance(0.3) ? WHITE : C[5], 1, 1 - smooth(0.5, 1, u), 0.3);
    });
    const s = Math.sin(Math.PI * Math.min(1, q * 1.4));
    if (s > 0) sparkle(p, 0, -2, 2 + 6 * s, C[6], C[4], 0.4);
  },
};
