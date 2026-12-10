"""Titolo, editore, licenza e DOI dei dataset GBIF che contano di piu' per Milano (chiesti uno per uno all'API)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gbif import *
chiavi = ['4fa7b334-ce0d-4e88-aaae-2e0c138d049e','7daaf1d0-b66c-437d-af45-835a81997af1','50c9509d-22c7-4a22-a47d-8c48425ef4a7','a722377c-ceda-4d15-b02a-f5c7c6a07652','14d5676a-2c54-4f94-9023-1e8dcd822aa0','7a3679ef-5582-4aaa-81f0-8c2545cafc81','6e2b9ea6-4468-42b9-8d47-ebac908ce370','14476c1d-496e-44c1-b31c-3c52c400d765','8a863029-f435-446a-821e-275f4f641165','fb9863f4-68cf-4e90-bc4d-2b15bdebf889','43411a7a-1503-4391-9791-e33801752053','6ff8b3b0-ef0f-4f79-a310-5a5615c6aa0b']
out = {}
for k in chiavi:
    d = get('dataset/' + k)
    out[k] = {'titolo': d.get('title'), 'doi': d.get('doi'), 'licenza': d.get('license'), 'editore': None, 'citazione': (d.get('citation') or {}).get('text')}
    o = get('organization/' + d['publishingOrganizationKey']) if d.get('publishingOrganizationKey') else {}
    out[k]['editore'] = o.get('title')
    print(k[:8], out[k]['titolo'], '|', out[k]['editore'], '|', out[k]['doi'], '|', out[k]['licenza'])
json.dump(out, open(os.path.join(R, 'raw', 'dataset_info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
