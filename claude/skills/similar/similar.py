#!/usr/bin/env python3
"""Find the biggest App Store apps like ours: features, price and what reviewers say.

    python3 similar.py [--mac] [--top 8] "plant identifier" "plant care" ...
"""
import argparse, json, urllib.parse, urllib.request

p = argparse.ArgumentParser()
p.add_argument("terms", nargs="+")
p.add_argument("--mac", action="store_true")
p.add_argument("--top", type=int, default=8)
a = p.parse_args()


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


apps = {}
for t in a.terms:
    q = urllib.parse.urlencode({"term": t, "country": "us", "limit": 25,
                                "entity": "macSoftware" if a.mac else "software"})
    for r in get("https://itunes.apple.com/search?" + q)["results"]:
        apps[r["trackId"]] = r

for r in sorted(apps.values(), key=lambda r: -r.get("userRatingCount", 0))[:a.top]:
    print(f"\n## {r['trackName']} | {r.get('averageUserRating', 0):.1f} ({r.get('userRatingCount', 0)}) | "
          f"{r.get('formattedPrice', '?')} | {r['trackViewUrl'].split('?')[0]}")
    print(r["description"][:1800])
    try:
        feed = get(f"https://itunes.apple.com/us/rss/customerreviews/id={r['trackId']}/sortby=mosthelpful/json")
        entries = feed["feed"].get("entry", [])
        for e in [e for e in entries if "im:rating" in e][:6]:
            print(f"  [{e['im:rating']['label']}*] {e['title']['label']}: {e['content']['label'][:220]!r}")
    except Exception as e:
        print("  reviews unavailable:", e)
