import urllib.request
import json

headers = {
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}
url = "https://loads.ati.su/webapi/public/v1.0/loads/search"

for name, cid in [("Китай", 50), ("Турция", 33), ("Польша", 28), ("Узбекистан to", 14)]:
    payload = {
        "page": 1,
        "items_per_page": 10,
        "filter": {
            "from": {"id": str(cid), "type": 0} if name != "Узбекистан to" else {"id": "14", "type": 0},
            "weight": {"min": 18}
        }
    }
    if name == "Узбекистан to":
        payload["filter"] = {"to": {"id": "14", "type": 0}, "weight": {"min": 18}}
        
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"{name}: Success! Loads={len(data.get('loads', []))}, Total={data.get('totalItems')}")
    except urllib.error.HTTPError as e:
        print(f"{name}: HTTP Error {e.code}: {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"{name}: Error {e}")
