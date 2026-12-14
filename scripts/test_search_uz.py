import urllib.request
import json

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}

url = "https://loads.ati.su/webapi/public/v1.0/loads/search"

# Test 1: from Uzbekistan (id 14)
payload = {
    "page": 1,
    "items_per_page": 10,
    "filter": {
        "from": {
            "id": "14",
            "type": 0
        }
    }
}

req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("Status:", resp.status)
        data = json.loads(resp.read().decode('utf-8'))
        print("Success! Keys:", data.keys())
        loads = data.get("loads", [])
        print("Loads found:", len(loads))
        if loads:
            print("First load sample:")
            print("  Route:", loads[0].get("route"))
            print("  Load info:", loads[0].get("load"))
            print("  Cargo:", loads[0].get("cargo"))
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code, e.read().decode('utf-8'))
except Exception as e:
    print("Error:", e)
