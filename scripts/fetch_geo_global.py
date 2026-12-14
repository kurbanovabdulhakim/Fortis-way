import urllib.request
import json

headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://loads.ati.su/webapi/public/firms/v1.0/lists/geo/global"
with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
    data = json.loads(resp.read().decode('utf-8'))

print("Countries count:", len(data))
uz = [c for c in data if "узбек" in c.get("name", "").lower() or c.get("id") == 7 or c.get("code") == "UZ"]
print("Uzbekistan entry:", uz)
tr = [c for c in data if "турци" in c.get("name", "").lower() or c.get("code") == "TR"]
print("Turkey entry:", tr)
cn = [c for c in data if "китай" in c.get("name", "").lower() or c.get("code") == "CN"]
print("China entry:", cn)
pl = [c for c in data if "польш" in c.get("name", "").lower() or c.get("code") == "PL"]
print("Poland entry:", pl)
ir = [c for c in data if "иран" in c.get("name", "").lower() or c.get("code") == "IR"]
print("Iran entry:", ir)
