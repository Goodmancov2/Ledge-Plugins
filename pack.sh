#!/bin/zsh
# Packs every plugin into dist/ and signs the list.  ./pack.sh ../ledge
# Needs Ledge's source for its signing tool, and "Ledge update key" in the Keychain.
set -e -o pipefail
ledge="${1:?Where is the Ledge source?}"; ledge="${ledge:A}"
cd "${0:A:h}"
work=$(mktemp -d)
mkdir -p dist
python3 - $work/list.json <<'PY'
import hashlib, json, pathlib, re, sys
offers = []
for d in sorted(pathlib.Path("plugins").iterdir()):
    p = json.loads((d / "plugin.json").read_text())
    assert p["id"] == d.name, d
    assert (d / "icon.svg").read_text().startswith("<svg"), f"{d}/icon.svg must start with <svg"
    # Which Ledge it works with goes in the list only: older Ledges refuse packages with fields they don't know,
    # and a range can then grow without a new version. A short maximum covers everything under it: 0.9 allows 0.9.7.
    works = {k: p.pop(k, "") for k in ("min_ledge", "max_ledge")}
    low, high = works["min_ledge"], works["max_ledge"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", low), f"{d}: min_ledge must look like 0.5.0"
    assert re.fullmatch(r"\d+(\.\d+){0,2}", high), f"{d}: max_ledge must look like 0.9 or 0.9.2"
    n = [int(x) for x in high.split(".")]
    assert [int(x) for x in low.split(".")][:len(n)] <= n, f"{d}: min_ledge is above max_ledge"
    # Beta plugins are tagged and hidden until someone turns them on. Ledge 0.8.0 is the first that knows of them.
    beta = p.pop("beta", False)
    assert not beta or [int(x) for x in low.split(".")] >= [0, 8, 0], f"{d}: a beta plugin needs min_ledge 0.8.0 or later"
    body = json.dumps({**p, "icon": (d / "icon.svg").read_text().strip(), "html": (d / "index.html").read_text()}, ensure_ascii=False).encode()
    f = pathlib.Path(f"dist/{p['id']}-{p['version']}.json")
    # A published version never changes: Ledge would refuse it, and people couldn't tell the two apart.
    assert not f.exists() or f.read_bytes() == body, f"{f} is already published. Raise the version in plugin.json."
    f.write_bytes(body)
    # The readme also goes in the list only. Ledge shows it as text, under the plugin's name: the title is left out.
    readme = re.sub(r"^# .*\n+", "", (d / "README.md").read_text()).strip() if (d / "README.md").exists() else ""
    assert len(readme) <= 4000, f"{d}/README.md is longer than Ledge shows"
    offers.append({k: p[k] for k in ("id", "name", "version", "api", "about", "hosts", "links")} | ({"lights": True} if p.get("lights") else {}) | ({"home": True} if p.get("home") else {}) | ({"app": p["app"]} if p.get("app") else {}) | works | ({"readme": readme} if readme else {}) | ({"beta": True} if beta else {}) | {"size": len(body), "sha256": hashlib.sha256(body).hexdigest()})
pathlib.Path(sys.argv[1]).write_text(json.dumps({"plugins": offers}, ensure_ascii=False))
PY
(cd "$ledge" && security find-generic-password -s "Ledge update key" -w | cargo run -q --example sign "ledge plugins" $work/list.json)
python3 -c 'import json, sys; json.dump({"sig": open(sys.argv[1] + ".sig").read(), "body": open(sys.argv[1]).read()}, open("dist/index.json", "w"), ensure_ascii=False)' $work/list.json
echo "packed: $(ls dist)"
