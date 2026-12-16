# makefun-sofa-fluff

[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/hassh353/makefun-sofa-fluff/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/hassh353/makefun-sofa-fluff/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

Entry for the make.fun bounty **"Sofa Fluff Denial: Pairwise Image Judge"**
(`u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`).

An original editorial cartoon, drawn entirely by code: a golden retriever
sits proudly in front of a teal sofa — chest out, front legs straight, chin
up, muzzle turned away, pupils darted sideways under raised innocent brows,
wearing a smug little smile and a speech bubble that says "WASN'T ME!" —
while exploded cushion fluff covers the sofa, the rug, the air, its head,
its ears, its chin, its chest and its paw. Both seat cushions are torn open
with jagged wounds, a whole cushion lies ripped on the floor, and the paw
picture on the wall hangs crooked.

## Run

```sh
python3 main.py
```

Stdlib only, no dependencies. The scene is rasterised at 2x with scanline
shape fills (ellipses, rounded rectangles, polygons, thick paths, arcs and
a tiny stroke font), box-downsampled to 1024x1024 for anti-aliasing, and
written as a PNG to `/output/entry.png` (falling back to `./output/entry.png`
when `/output` is not writable). The program asserts the result is within
the 1 MiB gate limit.

See `TEST_RESULTS.md` for gate verification and `TRANSCRIPT.md` for the
build log.
