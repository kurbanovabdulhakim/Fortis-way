import urllib.request
import json

headers = {
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}
url = "https://loads.ati.su/gw/gis-dict/public/v1/autocomplete/suggestions"

# Let's search countries
for name in ["Узбекистан", "Китай", "Турция", "Иран", "Польша", "Россия"]:
    payload = {"prefix": name, "suggestion_types": 4, "limit": 2} # 4 for country or 1/2/4
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"=== {name} ===")
            for s in data.get('suggestions', []):
                print(" ", s)
    except Exception as e:
        print(f"Error {name}: {e}")
