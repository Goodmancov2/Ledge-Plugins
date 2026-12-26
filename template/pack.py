#!/usr/bin/env python3
"""Checks and packs your Ledge plugins.

  ./pack.py              packs everything in plugins/ into dist/, which is what Ledge reads
  ./pack.py show tally   opens one plugin in your browser, to try it while you write it
"""
import hashlib, json, pathlib, re, sys, webbrowser

HERE = pathlib.Path(__file__).resolve().parent
FIELDS = {"id", "name", "version", "api", "height", "about", "hosts", "links", "min_ledge", "max_ledge"}


def need(ok, why):
    if not ok:
        sys.exit("Not packed. " + why)


def read(d):
    p = json.loads((d / "plugin.json").read_text())
    at = f"plugins/{d.name}/"
    beta = p.pop("beta", False)
    need(isinstance(beta, bool), f"{at}: beta must be true or false")
    need(set(p) == FIELDS, f"{at}plugin.json must have exactly these: {', '.join(sorted(FIELDS))}")
    need(p["id"] == d.name and re.fullmatch(r"[a-z0-9-]{1,24}", p["id"]), f"{at}: the id must be the folder's name: small letters, digits and dashes, up to 24")
    need(1 <= len(p["name"]) <= 24, f"{at}: the name can have up to 24 characters")
    need(len(p["about"]) <= 100, f"{at}: about can have up to 100 characters")
    need(re.fullmatch(r"\d+\.\d+\.\d+", p["version"]), f"{at}: the version must look like 1.0.0")
    need(p["api"] == 1, f"{at}: api must be 1")
    need(120 <= p["height"] <= 400, f"{at}: the height must be 120 to 400")
    need(len(p["hosts"]) <= 8 and len(p["links"]) <= 8, f"{at}: up to 8 hosts and 8 links")
    for h in p["hosts"] + p["links"]:
        need(re.fullmatch(r"([a-z0-9-]+\.)+[a-z]{2,}", h), f"{at}: {h} must be a plain host name, such as api.example.com")
    low, high = p["min_ledge"], p["max_ledge"]
    need(re.fullmatch(r"\d+\.\d+\.\d+", low) and re.fullmatch(r"\d+(\.\d+){0,2}", high), f"{at}: min_ledge must look like 0.8.0, and max_ledge like 0.9 or 0.9.2")
    need(not beta or [int(x) for x in low.split(".")] >= [0, 8, 0], f"{at}: a beta plugin needs min_ledge 0.8.0 or later")
    n = [int(x) for x in high.split(".")]
    need([int(x) for x in low.split(".")][:len(n)] <= n, f"{at}: min_ledge is above max_ledge")
    icon = (d / "icon.svg").read_text().strip()
    need(icon.startswith("<svg"), f"{at}icon.svg must start with <svg")
    guide = d / "README.md"
    readme = re.sub(r"^# .*\n+", "", guide.read_text()).strip() if guide.exists() else ""
    need(len(readme) <= 4000, f"{at}README.md can have up to 4000 characters")
    return p, icon, (d / "index.html").read_text(), {"readme": readme, "beta": beta}


def pack():
    (HERE / "dist").mkdir(exist_ok=True)
    offers = []
    for d in sorted(x for x in (HERE / "plugins").iterdir() if x.is_dir()):
        p, icon, html, more = read(d)
        works = {k: p.pop(k) for k in ("min_ledge", "max_ledge")}
        body = json.dumps({**p, "icon": icon, "html": html}, ensure_ascii=False).encode()
        need(len(body) <= 1 << 20, f"{d.name} is over 1 MB")
        f = HERE / f"dist/{p['id']}-{p['version']}.json"
        need(not f.exists() or f.read_bytes() == body, f"{f.name} is packed already and has changed. Raise the version in plugin.json, or delete {f.name} if nobody has it yet")
        f.write_bytes(body)
        p.pop("height")
        offers.append({**p, **works, **more, "size": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    (HERE / "dist/index.json").write_text(json.dumps({"body": json.dumps({"plugins": offers}, ensure_ascii=False)}, ensure_ascii=False))
    print("Packed:", ", ".join(f"{o['name']} {o['version']}" for o in offers))


def show(name):
    p, _, html, _ = read(HERE / "plugins" / name)
    # Stands in for what Ledge gives a page. Sites may refuse a browser that they would let Ledge read.
    api = """window.ledge = { glance: false, ondata: null, data: JSON.parse(localStorage.getItem(%s)), save(v) { this.data = v; localStorage.setItem(%s, JSON.stringify(v)); },
      get: u => { if (!%s.includes(new URL(u).host)) return Promise.reject(new Error("That address isn't in the plugin's list")); return fetch(u).then(r => r.ok ? r.text() : Promise.reject(new Error(r.status))); },
      open: u => console.log('Would open', u), focus() {}, more() {} };""" % (json.dumps(name), json.dumps(name), json.dumps(p["hosts"]))
    page = (f'<!doctype html><meta charset="utf-8"><title>{name}</title><style>{(HERE / "page.css").read_text()}</style>'
            f'<style>html{{background:#444}}body{{width:588px;height:{p["height"] - 68}px;margin:40px auto;box-shadow:0 0 0 16px #000}}</style><script>{api}</script>{html}')
    out = HERE / f"show-{name}.html"
    out.write_text(page)
    webbrowser.open(out.as_uri())


if len(sys.argv) == 3 and sys.argv[1] == "show":
    show(sys.argv[2])
elif len(sys.argv) == 1:
    pack()
else:
    sys.exit(__doc__)
