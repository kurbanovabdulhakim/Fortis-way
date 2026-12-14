import urllib.request
import json

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}

url = "https://loads.ati.su/webapi/public/v1.0/loads/search"
payload = {
    "page": 1,
    "items_per_page": 10
}

data = json.dumps(payload).encode('utf-8')
req = urllib.request.Request(url, data=data, headers=headers)
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("Status:", resp.status)
        res_data = json.loads(resp.read().decode('utf-8'))
        print("Response keys:", res_data.keys())
        if "loads" in res_data:
            print("Loads count:", len(res_data["loads"]))
            if res_data["loads"]:
                print("First load sample:", json.dumps(res_data["loads"][0], ensure_ascii=False)[:300])
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code, e.read().decode('utf-8'))
except Exception as e:
    print("Error:", e)
