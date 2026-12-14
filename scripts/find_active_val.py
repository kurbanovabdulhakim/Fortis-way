import urllib.request
import json

headers = {
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}
url = "https://loads.ati.su/gw/gis-dict/public/v1/autocomplete/suggestions"

for val in [1, 2, 3, 4, 7, 15, 31, 63, 127]:
    payload = {"prefix": "Ташкент", "suggestion_types": val, "limit": 3}
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if data.get('suggestions'):
                print(f"Val {val} found suggestions:")
                for s in data['suggestions']:
                    print(" ", s)
                break
    except Exception as e:
        pass
