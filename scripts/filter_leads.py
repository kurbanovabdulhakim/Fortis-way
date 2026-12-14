# -*- coding: utf-8 -*-
import json
import re

with open('scripts/firm_logisticgroup_all.json', 'r', encoding='utf-8') as f:
    posts = json.load(f)

china_keywords = ['китай', 'хитой', 'china', 'хоргос', 'харгус', 'khorgos', 'алашанькоу', 'кашгар', 'улугчат', 'урумчи']
tip_keywords = ['турци', 'туркия', 'turkey', 'стамбул', 'текирдаг', 'иран', 'iran', 'тегеран', 'польш', 'poland', 'варшав']

print(f"Total posts loaded: {len(posts)}")

china_matches = []
tip_matches = []

for p in posts:
    t = p['text']
    lower = t.lower()
    
    is_china = any(k in lower for k in china_keywords)
    is_tip = any(k in lower for k in tip_keywords)
    
    if is_china:
        china_matches.append(p)
    if is_tip:
        tip_matches.append(p)

print(f"China related posts: {len(china_matches)}")
print(f"Turkey/Iran/Poland related posts: {len(tip_matches)}")

print("\n================== TURKEY / IRAN / POLAND POSTS ==================")
for p in tip_matches:
    print(f"ID: {p['post_id']} ({p['time']})")
    print(p['text'])
    print("-" * 50)

print("\n================== CHINA POSTS ==================")
for p in china_matches:
    print(f"ID: {p['post_id']} ({p['time']})")
    print(p['text'])
    print("-" * 50)
