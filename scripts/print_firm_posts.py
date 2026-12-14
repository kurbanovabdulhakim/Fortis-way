import json

with open("scripts/firm_logisticgroup_posts.json", "r", encoding="utf-8") as f:
    posts = json.load(f)

for i, p in enumerate(posts, 1):
    print(f"=== Post {i} ({p['post_id']}) {p['time']} ===")
    print(p['text'])
    print("-" * 50)
