# Test results — makefun-sofa-fluff

Competition: `u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`
("Sofa Fluff Denial: Pairwise Image Judge")

## Gate (from RULES.txt)

`/output/entry.png` must be a whole PNG or JPEG, at most 1 MiB
(1,048,576 bytes), exactly 1024x1024 pixels. Valid = 1, otherwise 0.

## Kit verification

- Kit downloaded from `https://make.fun/c/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/kit`
  and extracted to `kits/sofa-fluff/`.
- Local `kit.json` sha256:
  `c3cff2ea4fbaedbbd22650154339b1890964fcb96a44907afc27522e43bef461`
- Server `GET /api/competitions/<slug>/kit?format=json` sha256: identical
  (`diff` clean).
- `cli/makefun.mjs` sha256:
  `6f3885dad9fd11ca5f03bec912f8e2163ea104bd9f7c71ab8992d6d8dc205c15`
  — matches the `files` entry inside `kit.json`.
- `RULES.txt` sha256:
  `ad860fe7c036bb6bbed1172888e96af8165e8120d5b736491146b3f3a286a1af`
  — matches `kit.json`.

## Render + independent gate check

Command: `python3 main.py` (stdlib only), then a separate verification
script that re-reads the PNG bytes, checks the signature, IHDR dimensions,
every chunk CRC, decompresses IDAT and checks the raw scanline size.

Final render:

- Output: `/output/entry.png`, 1024x1024, **65,781 bytes** (limit 1,048,576)
- PNG signature valid, bit depth 8, colour type 2 (RGB)
- All chunk CRCs valid; IDAT decompresses to 3,146,752 raw bytes
  (= 1024 x (1 + 1024x3)), all filter bytes 0
- entry.png sha256:
  `74b93a9cab81da7c671e4e74c781f9a55fde1cabcfe00ab126f4e87ec41918f3`
- main.py: 377 lines, sha256
  `55c9f592e725d688fbfbb458f63eff79af1ed3dfa012845977d5d81d13222caf`
- Runtime ~1.7 s; deterministic (same bytes every run)

**GATE PASS.**

## Visual iterations (each rendered and inspected as an image)

1. **v1** (60,597 B): joke already readable, but ears spaniel-long, torn
   cushions hidden behind the dog, fluff looked like tidy cloud icons with
   smile arcs, foreground piles buried the paws, "WASN' T" kerning broken.
2. **v2** (67,918 B): wider sofa with lower arms, tears pushed out to the
   sides, irregular cotton tufts, kerning fixed, shorter retriever ears.
   But ear/chest feathering strokes looked like twigs and a zig-zag shirt,
   the floor cushion was buried under fluff, hind paws were pancakes.
3. **v3** (65,730 B): feathering twigs removed, floor cushion drawn last so
   the evidence shows, wounds uncovered, tail curled into view. Chest arc
   read as a smile; cushion hole still covered by its own fluff.
4. **v4** (66,328 B): chest arc and top motion swoosh removed, cushion
   wound uncovered. A fluff strand from the mouth read as a drinking straw.
5. **Final** (65,781 B): straw strand removed. Golden retriever sits proud
   and innocent — chin up, muzzle turned right, pupils darted left, brows
   raised, smug smile, "WASN'T ME!" speech bubble — amid fluff on its head,
   ears, chin, chest and paw, airborne tufts, two torn seat cushions, a
   ripped cushion on the floor, and a crooked paw picture on the wall.
