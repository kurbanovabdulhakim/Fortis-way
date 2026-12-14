import urllib.request
import json
from datetime import datetime

headers = {
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}
url = "https://loads.ati.su/webapi/public/v1.0/loads/search"

# Let's search from Uzbekistan (id 14) and to Uzbekistan (id 14)
payload = {
    "page": 1,
    "items_per_page": 5,
    "filter": {
        "from": {"id": "14", "type": 0}
    }
}

req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode('utf-8'))

loads = data.get("loads", [])
if loads:
    l0 = loads[0]
    print("Top-level keys in load object:", l0.keys())
    for k in ["dates", "changeDate", "addDate", "date", "created", "publishedDate", "route", "load", "loading", "unloading"]:
        if k in l0:
            print(f"Key '{k}':", json.dumps(l0[k], ensure_ascii=False))
