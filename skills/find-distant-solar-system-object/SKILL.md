---
name: "find-distant-solar-system-object"
description: "Search public DECam archive images for new distant Solar System bodies (TNOs, sednoids) with shift-and-stack, check every detection against known objects, and report leads honestly."
---

# Find a distant Solar System object in archive data

Guide a person through a digital-tracking (shift-and-stack) search of archival DECam images for faint, slow-moving bodies beyond Neptune. The tested pipeline lives in the public repo https://github.com/RichardAtCT/everything-orrery under `hunt/`. Use it rather than writing a new one.

## 0. Set up (first time)

```
git clone https://github.com/RichardAtCT/everything-orrery
cd everything-orrery/hunt
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

- Needs Python 3.10+, internet access to `astroarchive.noirlab.edu` and `ssp.imcce.fr` (SkyBoT), 4+ cores and ~20 GB of free disk for scratch. Claude Code on the person's own computer (or a cloud session with full network access) works; a sandbox without outbound network does not.
- Before a real field, prove the setup on the pilot field below: index it, run a few CCDs, and check that known TNOs come back.
- All commands below run from `everything-orrery/hunt`.

## Ground rules (say these up front)

- Expect known objects first. Recovering them blind is the proof the pipeline works.
- Honest odds of a genuinely new distant object in one field are low (roughly 1 in 20 per well-chosen field, lower for sednoids). Say so.
- Anything not matched to a known object is a **lead**, never a "discovery" or "new object", in messages, files, commit messages or posts.
- Only the Minor Planet Center designates new objects. Nothing goes to the MPC, social media or a public list without the person's explicit go-ahead.
- Single-night tracklets are rarely accepted by the MPC. A credible lead needs the same motion on two or more nights.

## 1. Pick a field

Good fields are long single-night sequences from programs that were not themselves hunting Solar System objects (deep variable-star, supernova or galaxy surveys):

- at least 15 exposures spanning 2.5 h or more in one band (r, i or z best), on 2+ nights within a few days;
- ecliptic latitude between about 8 and 20 degrees (closer than ~8 degrees drowns in main-belt asteroid streaks; much further has few TNOs);
- galactic latitude beyond 15 degrees (crowded star fields break the static mask);
- proprietary period over (`release_date` in the past).

Skip programs whose PI already searched them for TNOs (DES, DEEP, and similar). Check recent papers (arXiv: OrbitSift/Cerati 2026 linked all public DECam catalogues to r~23.5, so the niche is fainter, stacked depth r~25+).

Build an exposure index with the NOIRLab Astro Data Archive API (POST JSON to `https://astroarchive.noirlab.edu/api/adv_search/find/?rectype=file&limit=5000`, `outfields` md5sum, archive_filename, ra_center, dec_center, ifilter, exposure, dateobs_center, caldat, proposal, release_date; `search` [["instrument","decam"],["proc_type","instcal"],["ra_center",lo,hi],["dec_center",lo,hi]]). `python src/build_index.py TAG RA_MIN RA_MAX DEC_MIN DEC_MAX` does this and caches the answer as `data/raw/decam_instcal_TAG.parquet` with the query and a timestamp (never re-queried unless `--refresh`); it prints the longest single-night sequences in the box. Keep boxes to a few degrees, or it hits `--limit`. `python src/targets.py` then ranks every cached field-night by predicted stack depth (and looks up each program's PI, so known TNO programs can be skipped).

Pilot / truth field (tested): `python src/build_index.py walker 176.8 177.8 -18.8 -17.8`, then a quick check of one night and two CCDs: `python src/run_field.py walker 177.32 -18.33 i 2017-03-20 --dmin 30 --ccds 20-21 --workers 2` and `python src/summary.py walker`. Tested from a fresh clone: ~30 min (mostly downloading one night, ~12 GB, deleted afterwards), 5-sigma stack depth about i 25.9, 50% of fakes recovered at i ~26. For the full field use all three nights and leave out `--ccds` (several hours). The full field recovers known TNOs 2014 FJ70 and 2013 SM102 blind; stack depth about i 25.7.

## 2. Run the tracker

```
python src/run_field.py FIELD RA DEC BAND NIGHT1,NIGHT2,NIGHT3 --workers 3 --dmin 30
```

- Downloads whole exposures (`/api/retrieve/<md5>/`, about 8 parallel; per-HDU downloads are slow) into scratch, about 5-12 GB per night. Delete scratch after each night.
- Per CCD-night: align, build the static template from the EARLIEST and LATEST frames (a slow mover sits in a plain median), subtract, mask, inject ~25 fake movers, shift-and-stack over a rate lattice for 30-1000 au, keep 5-sigma peaks.
- Dithered programs need neighbouring CCDs per exposure. Budget about 1 CCD-night per minute on 4 cores; a 3-night field of 61 CCDs takes ~3 h.
- Use `--dmin 30` when you want known TNOs as a truth test; 50 for a sednoid-only search.

## 3. Measure what you could have found

`python src/summary.py FIELD` gives area, 5-sigma stack depth and the 50% fake-recovery magnitude. Report these with any result: a null result with a measured depth is a result. Movers slower than ~1"/hr (>150 au) that are bright can be masked as static; say so.

## 4. Link and vet

- `python src/link.py FIELD` links detections across nights (consistent rate and direction, bound orbit).
- `src/truth.py` / `truthcheck.py`: list known TNOs in the footprint (SkyBoT + JPL Horizons) and confirm the pipeline recovered them blind. If a bright known object was missed, debug before trusting any lead.
- Every surviving link: run `src/known.py RA DEC MJD 5` (SkyBoT), MPChecker, and the Everything Orrery "Is it known?" check (https://richardatct.github.io/everything-orrery/, Find tab; paste the detections, it also writes MPC 80-column lines). Look at stamps for each night: reject column artefacts, satellite trails, residuals of bright stars, ghosts and edge effects.
- `forced.py` re-searches a lead at its predicted position on other nights; `fit3d.py` gives the bound distance range.

## 5. Report

- Write a short summary per field: depth, fakes recovered, known objects recovered, leads with stamps, rate, direction, magnitude, distance range, and why each is or is not convincing.
- A lead seen on 2+ nights and absent from SkyBoT/MPChecker can be shared as an unconfirmed candidate (the Everything Orrery Candidates tab opens a prefilled GitHub issue; a bot re-checks it against all known orbits), clearly labelled as a lead.
- Draft MPC astrometry (ADES preferred, or 80-column) only when the person asks, and send nothing without their approval. Point them to the MPC astrometry guide: https://docs.minorplanetcenter.net/mpc-ops-docs/astrometry/getting-started/

## Pitfalls seen before

- Static masks built from a full-night median hide slow movers; hot-pixel masks must be compact-only.
- Persistence (latent images) radius must scale with the maximum trial rate.
- Near-ecliptic fields (|beta| < 4 degrees) produce thousands of asteroid streak false positives.
- The NOIRLab proxy drops connections: use short timeouts and retries.
- A weak 2-night pair that a forced search on a third night does not confirm is most likely noise: say so plainly.