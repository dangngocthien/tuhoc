import { PAL, fit, cycle, TAU, WHITE, sparkle } from "../../core/index.js";

export const meta = {
  name: "Kiem tu tien", desc: "A slender flying sword tilted in the air: jade-edged qi blade with a hot spine, pulses climbing it, a rune ring circling its middle, a gold tassel and rising qi.",
  tags: ["kho-do"], size: [64, 80], origin: [32, 44], duration: 3, loop: true, fps: 30, bg: "dark",
  options: { palette: PAL.ice, seed: 4, tilt: 0.38 },
};

export function draw(p, t, o) {
  const C = fit(o.palette, 8), G = fit(PAL.gold, 8), J = fit(PAL.leaf, 8), ph = t / meta.duration, A = o.tilt;
  const cy = Math.sin(ph * TAU) * 1.5, sA = Math.sin(A), cA = Math.cos(A);
  const L = (u, v) => [sA * u + cA * v, -cA * u + sA * v + cy];
  // rune ring on a tilted plane around the blade's middle: far half dim and behind, near half bright
  const ring = (back) => {
    for (let i = 0; i < 64; i++) {
      const a = (i / 64) * TAU + ph * TAU, s = Math.sin(a);
      if ((s < 0) !== back) continue;
      const [cx, cyy] = L(11, 0), x = cx + Math.cos(a) * 14, y = cyy + s * 4.5;
      p.px(x, y, back ? C[2] : i % 8 === 0 ? WHITE : i % 2 ? C[5] : C[4]);
    }
  };
  p.glow(...L(14, 0), 30, C[3], 0.22);
  ring(true);
  // blade: hard steps, light edge / mid / shade, one hot spine
  p.poly([L(37, 0), L(25, -1.5), L(-4, -1.8), L(-4, 0)], C[5]);
  p.poly([L(37, 0), L(25, 1.5), L(-4, 1.8), L(-4, 0)], C[3]);
  p.line(...L(-3, -1.8), ...L(25, -1.5), C[6]);
  p.line(...L(-3, 1.8), ...L(25, 1.5), C[2]);
  p.line(...L(-3, 0), ...L(36, 0), C[7]);
  p.px(...L(37, 0), WHITE);
  for (let i = 0; i < 4; i++) p.glow(...L(2 + i * 9, 0), 8, C[5], 0.14);
  // pulses climbing the spine, and a glint
  for (let i = 0; i < 2; i++) {
    const g = (ph * 2 + i / 2) % 1, u = -2 + g * 38, k = Math.sin(Math.PI * g);
    p.glow(...L(u, 0), 9, WHITE, 0.5 * k);
    p.line(...L(u - 2, 0), ...L(u + 2, 0), WHITE);
  }
  sparkle(p, ...L(37, 0), 1 + 2.5 * Math.sin(ph * TAU * 2) ** 2, WHITE, C[5], 0.5);
  // jade crossguard, grip, bead, gold tassel
  p.line(...L(-5, -3.5), ...L(-5, 3.5), J[6]); p.line(...L(-6, -2.5), ...L(-6, 2.5), J[3]);
  p.line(...L(-7, 0), ...L(-14, 0), G[2]); p.line(...L(-7, 0.8), ...L(-14, 0.8), G[1]);
  p.circle(...L(-15.5, 0), 1.5, J[6]); p.px(...L(-15.5, -0.8), J[7]);
  for (let i = 0; i < 10; i++) p.px(...L(-18 - i * 1.4, Math.sin(ph * TAU * 2 + i * 0.6) * (0.4 + i * 0.25)), i % 3 ? G[6] : G[4]);
  p.circle(...L(-32, Math.sin(ph * TAU * 2 + 6) * 2.5), 1.3, G[6]);
  ring(false);
  // qi drifting off the blade
  cycle(t, meta.duration, 10, o.seed, (r) => r.range(1.2, 2), (age, life, r) => {
    const k = age / life, [x, y] = L(r.range(0, 34), r.range(-3, 3));
    p.dot(x - k * 4, y - k * 14, r.chance(0.3) ? WHITE : C[5], 1 - k);
  });
}
