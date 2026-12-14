import { PAL, fit, cycle, TAU, WHITE, sparkle } from "../../core/index.js";

export const meta = {
  name: "Ngoc tu tien", desc: "A spirit pearl hangs in the air: a hard-stepped lit sphere, a white-hot core, qi swirling inside, three motes orbiting it, a breathing halo and rising qi.",
  tags: ["kho-do"], size: [48, 48], origin: [24, 24], duration: 3, loop: true, fps: 30, bg: "dark",
  options: { palette: PAL.ice, seed: 10 },
};

export function draw(p, t, o) {
  const C = fit(o.palette, 8), ph = t / meta.duration, cy = Math.sin(ph * TAU) * 1.5, R = 8.5;
  const breathe = Math.sin(ph * TAU * 2);
  p.glow(0, cy, 28, C[3], 0.26 + 0.07 * breathe);
  p.glow(0, cy, 14, C[5], 0.2);
  const orb = (back) => {
    for (let k = 0; k < 3; k++) {
      const a = -ph * TAU + (k * TAU) / 3, s = Math.sin(a);
      if ((s < 0) !== back) continue;
      const x = Math.cos(a) * 13, y = cy + s * 4 - 1;
      p.glow(x, y, 5, C[5], 0.4);
      p.px(x, y, back ? C[3] : WHITE); if (!back) p.px(x + 1, y, C[6]);
    }
  };
  orb(true);
  p.shade(-R - 1, cy - R - 1, R + 1, cy + R + 1, (x, y) => {
    const dx = x, dy = y - cy, d = Math.hypot(dx, dy);
    if (d > R) return;
    const nx = dx / R, ny = dy / R, nz = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny));
    if (d > R - 1.1) return nx * 0.7 + ny * 0.7 > 0.55 ? C[6] : C[1];            // dark rim, bright lower-right reflection
    let lam = Math.max(0, -0.5 * nx - 0.6 * ny + 0.62 * nz);
    lam += 0.15 * Math.sin(Math.atan2(dy, dx) * 2 + d * 0.7 - ph * TAU * 2);        // qi swirling inside
    if (d < 2.2) return WHITE;
    if (d < 4) return C[7];
    return C[Math.max(2, Math.min(6, 2 + Math.floor(lam * 4.5)))];
  });
  p.px(-4, cy - 4, WHITE); p.px(-5, cy - 3, WHITE); p.px(-4, cy - 3, WHITE);
  orb(false);
  sparkle(p, -4, cy - 4, 1 + 2.5 * Math.sin(ph * TAU) ** 2, WHITE, C[5], 0.5);
  cycle(t, meta.duration, 10, o.seed, (r) => r.range(1.2, 2), (age, life, r) => {
    const k = age / life;
    p.dot(r.range(-7, 7) + Math.sin(k * 6 + age) * 1.5, cy + 7 - k * 18, r.chance(0.3) ? WHITE : C[5], 1 - k);
  });
}
