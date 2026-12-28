"""downloads the two textures of the film from Poly Haven (CC0) into tex/"""
import json, os, urllib.request
g = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ex-nihilo"}), timeout=120).read(); os.makedirs("tex", exist_ok=True)
for n in ("smooth_concrete_floor", "oak_veneer_01"):
    d = json.loads(g(f"https://api.polyhaven.com/files/{n}"))
    for k, o in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor")):
        if k in d: open(f"tex/{n}_{o}.jpg", "wb").write(g(d[k]["4k"]["jpg"]["url"]))
    print(n)
