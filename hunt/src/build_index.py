"""Build (or reuse) a cached DECam exposure index for a sky box from the NOIRLab Astro Data Archive.
usage: build_index.py TAG RA_MIN RA_MAX DEC_MIN DEC_MAX [--limit 20000] [--refresh]
Writes data/raw/decam_instcal_TAG.parquet plus TAG.query.json (the query text and a UTC timestamp).
An existing cache is never re-queried unless --refresh is given."""
import sys, os, json, time, argparse, datetime
import pandas as pd, requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://astroarchive.noirlab.edu/api/adv_search/find/?rectype=file&limit={}'
FIELDS = ['md5sum', 'archive_filename', 'ra_center', 'dec_center', 'ifilter', 'exposure',
          'dateobs_center', 'caldat', 'proposal', 'release_date']

ap = argparse.ArgumentParser()
ap.add_argument('tag'); [ap.add_argument(k, type=float) for k in ('ra_min', 'ra_max', 'dec_min', 'dec_max')]
ap.add_argument('--limit', type=int, default=20000); ap.add_argument('--refresh', action='store_true')
a = ap.parse_args()
out = f'{ROOT}/data/raw/decam_instcal_{a.tag}.parquet'
if os.path.exists(out) and not a.refresh:
    d = pd.read_parquet(out); print(f'cached: {out} ({len(d)} rows)'); sys.exit(0)
os.makedirs(os.path.dirname(out), exist_ok=True)
q = {'outfields': FIELDS, 'search': [['instrument', 'decam'], ['proc_type', 'instcal'],
                                     ['ra_center', a.ra_min, a.ra_max], ['dec_center', a.dec_min, a.dec_max]]}
for attempt in range(5):
    try:
        r = requests.post(URL.format(a.limit), json=q, timeout=180); r.raise_for_status(); res = r.json(); break
    except Exception as e:
        print('retry', attempt + 1, e, flush=True); time.sleep(5 * (attempt + 1))
else:
    sys.exit('archive query failed 5 times')
rows = [x for x in res[1:] if isinstance(x, dict)]
d = pd.DataFrame(rows, columns=FIELDS)
d.to_parquet(out, index=False)
json.dump({'url': URL.format(a.limit), 'query': q, 'rows': len(d),
           'fetched_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')},
          open(out.replace('.parquet', '.query.json'), 'w'), indent=1)
print(f'wrote {out} ({len(d)} rows)' + ('  NOTE: hit --limit, split the box' if len(d) >= a.limit else ''))
if len(d):
    d['band'] = d.ifilter.str.split().str[0]
    s = d[d.archive_filename.str.contains('_ooi_')].groupby(['caldat', 'band', 'proposal']).size()
    print('longest single-night sequences:'); print(s.sort_values(ascending=False).head(15).to_string())
