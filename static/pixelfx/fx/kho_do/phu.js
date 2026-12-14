import { PAL, fit, cycle, TAU, WHITE, sparkle, hex } from "../../core/index.js";

export const meta = {
  name: "Phu tu tien", desc: "A talisman strip floats and sways inside a slow ring of gold seal marks: forked parchment tails, a bold red rune that pulses with light, qi rising.",
  tags: ["kho-do"], size: [64, 72], origin: [32, 38], duration: 3, loop: true, fps: 30, bg: "dark",
  options: { palette: PAL.fire, seed: 11 },
};

export function draw(p, t, o) {
  const C = fit(o.palette, 8), G = fit(PAL.gold, 8), ph = t / meta.duration, cy = Math.sin(ph * TAU) * 1.5, A = Math.sin(ph * TAU) * 0.1;
  const PAPER = hex("#f4e4ac"), PAPER2 = hex("#d4b86e"), EDGE = hex("#7a5410"), RED = hex("#c23b27"), RED2 = hex("#ff7a52");
  const sA = Math.sin(A), cA = Math.cos(A), L = (u, v) => [sA * u + cA * v, -cA * u + sA * v + cy];
  const pulse = 0.5 + 0.5 * Math.sin(ph * TAU * 2), flap = Math.sin(ph * TAU * 2) * 1.2;
  const ring = (back) => {
    for (let i = 0; i < 54; i++) {
      const a = (i / 54) * TAU - ph * TAU, s = Math.sin(a);
      if ((s < 0) !== back) continue;
      const tick = i % 6 === 0, rr = tick ? 19 : 17.5;
      p.px(Math.cos(a) * rr, cy + s * rr * 0.3, back ? G[2] : tick ? G[7] : G[5]);
    }
  };
  p.glow(0, cy, 26, C[4], 0.16 + 0.08 * pulse);
  ring(true);
  p.poly([L(14, -8), L(14, 8), L(-11, 8), L(-15, 4 + flap), L(-11, 0), L(-15, -4 + flap), L(-11, -8)], EDGE);
  p.poly([L(13, -7), L(13, 7), L(-10, 7), L(-13.5, 3.8 + flap), L(-10, 0), L(-13.5, -3.8 + flap), L(-10, -7)], PAPER);
  p.poly([L(13, 2), L(13, 7), L(-10, 7), L(-10, 2)], PAPER2);
  p.poly([L(13, -7), L(13, 7), L(9, 7), L(9, -7)], RED);
  const r = (a, b, c, d) => { p.line(...L(a, b), ...L(c, d), RED); };
  r(6, 0, -8, 0); r(6, -4, 6, 4); r(3, -4, 3, 4); r(0, -4, 0, 4); r(-3, -3, -3, 3);
  r(-1, 4, -6, 4.5); r(3, -4, -1, -5.5); r(-8, 0, -10, -2.5); r(-5, -3, -5, 0);
  p.glow(...L(-1, 0), 9, RED2, 0.2 + 0.25 * pulse);
  p.px(...L(6, 0), RED2); p.px(...L(-8, 0), RED2); p.px(...L(0, 0), RED2);
  ring(false);
  sparkle(p, ...L(11, -6), 1 + 2 * pulse, WHITE, C[5], 0.4);
  cycle(t, meta.duration, 8, o.seed, (g) => g.range(1.2, 2), (age, life, g) => {
    const k = age / life, [x, y] = L(g.range(-9, 9), g.range(-6, 6));
    p.dot(x + Math.sin(k * 6 + age) * 1.5, y - k * 16, g.chance(0.3) ? WHITE : C[5], 1 - k);
  });
}
