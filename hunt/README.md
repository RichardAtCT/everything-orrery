# Distant-TNO digital-tracking search (archival DECam)

Exploratory code for a shift-and-stack ("digital tracking") search of long single-night DECam
sequences from the NOIRLab Astro Data Archive, aimed at very distant, slow Solar System bodies
(sednoid-like distances, 30-1000 au). The Claude skill in `../skills/find-distant-solar-system-object/` drives it step by step.

Setup: `pip install -r requirements.txt` (Python 3.10+). Quick test: `python src/build_index.py walker 176.8 177.8 -18.8 -17.8`, then
`python src/run_field.py walker 177.32 -18.33 i 2017-03-20 --dmin 30 --ccds 20-21` and `python src/summary.py walker`.

- `src/build_index.py`: query and cache the NOIRLab DECam exposure index for a sky box.
- `src/targets.py`: rank cached field-nights by predicted stack depth.
- `src/track.py`: per CCD-night alignment, fake injection, difference imaging, masking, shift-and-stack over a rate lattice.
- `src/run_field.py`: select exposures for a field and nights, download whole exposures to scratch, run the tracker in parallel.
- `src/link.py`: filter candidates and link them across nights.
- `src/truth.py`, `src/truthcheck.py`: blind recovery of known TNOs (SkyBoT + JPL Horizons).
- `src/forced.py`, `src/fit3d.py`: targeted re-search of a lead and a bound straight-line distance fit.
- `src/summary.py`: area, stack depth and fake-recovery completeness per field.

Anything this code finds that is not a known object is a lead to check, not a discovery.
Scripts locate the working root from their own path (`ROOT`); data and outputs go under `data/` and `out/` there.
