import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
req = urllib.request.Request('https://loads.ati.su/', headers=headers)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8', errors='replace')

chunk_urls = re.findall(r'src="([^"]+\.js[^"]*)"', html)

for c in chunk_urls:
    if c.startswith("//"): c = "https:" + c
    elif c.startswith("/"): c = "https://loads.ati.su" + c
    elif not c.startswith("http"): c = "https://loads.ati.su/" + c
    if "ati.su" not in c: continue
    
    try:
        req = urllib.request.Request(c, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            js = resp.read().decode('utf-8', errors='replace')
            if "/webapi/public/v1.0/loads/search" in js or "search_loads/public" in js:
                print(f"Found search call in: {c}")
                # print snippet
                idx = js.find("/webapi/public/v1.0/loads/search")
                if idx != -1:
                    print("Snippet 1:", js[max(0, idx-100):min(len(js), idx+300)])
                idx2 = js.find("search_loads/public")
                if idx2 != -1:
                    print("Snippet 2:", js[max(0, idx2-100):min(len(js), idx2+300)])
    except Exception as e:
        pass
