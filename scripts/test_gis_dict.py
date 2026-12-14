import urllib.request
import json

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}

url = "https://loads.ati.su/gw/gis-dict/public/v1/autocomplete/suggestions"
payload = {
    "prefix": "Узбекистан",
    "suggestion_types": [1, 2, 4], # country, region, city
    "limit": 5
}

req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        print("Status:", resp.status)
        data = json.loads(resp.read().decode('utf-8'))
        print("Data:", json.dumps(data, ensure_ascii=False, indent=2))
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code, e.read().decode('utf-8'))
except Exception as e:
    print("Error:", e)
