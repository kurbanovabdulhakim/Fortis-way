import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
req = urllib.request.Request('https://loads.ati.su/', headers=headers)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8', errors='replace')

chunk_urls = re.findall(r'src="([^"]+\.js[^"]*)"', html)
all_api = set()

for c in chunk_urls:
    if c.startswith("//"):
        c = "https:" + c
    elif c.startswith("/"):
        c = "https://loads.ati.su" + c
    elif not c.startswith("http"):
        c = "https://loads.ati.su/" + c
    
    if "ati.su" not in c:
        continue
        
    try:
        req = urllib.request.Request(c, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            js = resp.read().decode('utf-8', errors='replace')
            eps = re.findall(r'["\'](/webapi/[^"\']+)["\']', js)
            all_api.update(eps)
            loads_eps = re.findall(r'["\'](/[^"\']*loads[^"\']*)["\']', js)
            all_api.update([e for e in loads_eps if len(e) < 60 and "/" in e])
    except Exception as e:
        print(f"Error reading {c}: {e}")

print("All discovered endpoints in ATI.SU frontend bundles:")
for ep in sorted(all_api):
    print(" ", ep)
