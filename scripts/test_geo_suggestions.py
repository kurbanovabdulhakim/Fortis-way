import urllib.request
import urllib.parse
import json

headers = {'User-Agent': 'Mozilla/5.0'}
words = ["Узбекистан", "Ташкент", "Китай", "Турция", "Польша", "Иран"]

for w in words:
    u = f"https://loads.ati.su/webapi/v1.0/geo/suggestions?prefix={urllib.parse.quote(w)}"
    try:
        req = urllib.request.Request(u, headers=headers)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"Word: {w}")
            print(f"  Result: {data[:2] if isinstance(data, list) else data}")
    except Exception as e:
        print(f"Error {w}: {e}")
