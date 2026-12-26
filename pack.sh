#!/bin/zsh
# Packs every plugin into dist/ and signs the list.  ./pack.sh ../ledge
# Needs Ledge's source for its signing tool, and "Ledge update key" in the Keychain.
set -e -o pipefail
ledge="${1:?Where is the Ledge source?}"; ledge="${ledge:A}"
cd "${0:A:h}"
work=$(mktemp -d)
mkdir -p dist
python3 - $work/list.json <<'PY'
import hashlib, json, pathlib, sys
offers = []
for d in sorted(pathlib.Path("plugins").iterdir()):
    p = json.loads((d / "plugin.json").read_text())
    assert p["id"] == d.name, d
    assert (d / "icon.svg").read_text().startswith("<svg"), f"{d}/icon.svg must start with <svg"
    body = json.dumps({**p, "icon": (d / "icon.svg").read_text().strip(), "html": (d / "index.html").read_text()}, ensure_ascii=False).encode()
    f = pathlib.Path(f"dist/{p['id']}-{p['version']}.json")
    # A published version never changes: Ledge would refuse it, and people couldn't tell the two apart.
    assert not f.exists() or f.read_bytes() == body, f"{f} is already published. Raise the version in plugin.json."
    f.write_bytes(body)
    offers.append({k: p[k] for k in ("id", "name", "version", "api", "about", "hosts", "links")} | {"size": len(body), "sha256": hashlib.sha256(body).hexdigest()})
pathlib.Path(sys.argv[1]).write_text(json.dumps({"plugins": offers}, ensure_ascii=False))
PY
(cd "$ledge" && security find-generic-password -s "Ledge update key" -w | cargo run -q --example sign "ledge plugins" $work/list.json)
python3 -c 'import json, sys; json.dump({"sig": open(sys.argv[1] + ".sig").read(), "body": open(sys.argv[1]).read()}, open("dist/index.json", "w"), ensure_ascii=False)' $work/list.json
echo "packed: $(ls dist)"
