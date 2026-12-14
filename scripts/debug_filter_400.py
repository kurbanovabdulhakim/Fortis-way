import urllib.request
import json

headers = {
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}
url = "https://loads.ati.su/webapi/public/v1.0/loads/search"

payload = {
    "page": 1,
    "items_per_page": 10,
    "filter": {
        "from": {"id": "14", "type": 0},
        "weight": {"min": 18}
    }
}

req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
try:
    with urllib.request.urlopen(req) as resp:
        print("Success! Status:", resp.status)
        data = json.loads(resp.read().decode('utf-8'))
        print("Loads found with min weight 18:", len(data.get("loads", [])))
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code, e.read().decode('utf-8'))
