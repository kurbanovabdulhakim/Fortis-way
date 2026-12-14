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

for val in [0, 1, 2, 4, 7, 15, "City", "Country", "All"]:
    payload = {
        "prefix": "Узбекистан",
        "suggestion_types": val,
        "limit": 5
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"Success with {val}: {data}")
            break
    except urllib.error.HTTPError as e:
        pass
    except Exception as e:
        print(f"Error {val}: {e}")
