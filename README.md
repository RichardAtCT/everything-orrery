# Everything Orrery

A browser view of every known small body in the Solar System: all ~1.6 million
minor planets in the MPC's MPCORB file plus its ~1,000 comets, moved along their
orbits on the GPU (WebGL 2), with filters, search, an "Is it known?" sky-position
check, and a shared list of community candidates.

Live: https://richardatct.github.io/everything-orrery/

## Hunt with Claude

`skills/find-distant-solar-system-object/` is a Claude skill that walks you through a
shift-and-stack search of public DECam archive images for faint distant bodies, using the
pipeline in `hunt/`. Download it as a zip from the site's Hunt tab, or copy the folder:

- Claude Code: `cp -r skills/find-distant-solar-system-object ~/.claude/skills/`
- Claude app: Customize > Skills > upload the zip (code execution must be on).

Then ask: "Help me search an archive field for a distant Solar System object."
Anything it finds that is not a known object is a lead, not a discovery.

## Build the data and run locally

```
pip install numpy
bash tools/fetch_mpc.sh          # downloads the MPC files once into .mpc/, builds site/data
cd site && python3 -m http.server 8765
```

Hosting on GitHub Pages with issue-based submissions: see `DEPLOY.md`.

The data files (~60 MB) stay out of git. Format notes are in `build/build_data.py`.

## Accuracy

Positions are two-body orbits from the MPCORB epoch (2026 June 9 for 99.9% of objects).

- `test/accuracy.js`: against JPL Horizons, nine test objects (NEOs to Sedna) are within 0.54′
  six months either side of the epoch; two years out errors reach ~10′, ten years out up to ~1°
  for main-belt objects (planetary perturbations are ignored).
- `test/skybot_cone_check.js`: a 15′ cone at RA 80°, Dec +23° on 2026-12-12 returns all 17
  objects SkyBoT lists there, with offsets matching SkyBoT to ~0.5′.
- `test/candidate_match_check.js`: a two-detection track built from SkyBoT's position of
  (20671) 1999 UX48 is matched to that object.

## Candidates

The Candidates tab stores submissions in the artifact's shared database (`cands/{user}`
documents). A candidate is a lead, not a discovery: real discoveries are reported to the
Minor Planet Center, and the page drafts MPC 80-column lines for that.
