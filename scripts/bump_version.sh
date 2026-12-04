#!/usr/bin/env bash
# 플러그인 버전을 올린다. 버전이 그대로면 예인 쪽은 업데이트를 받지 않는다.
# 사용: bash scripts/bump_version.sh [patch|minor|X.Y.Z]   (기본 patch)
set -euo pipefail
cd "$(dirname "$0")/.."
F=.claude-plugin/marketplace.json
python3 - "$F" "${1:-patch}" <<'PY'
import json, sys, re
path, arg = sys.argv[1], sys.argv[2]
d = json.load(open(path, encoding="utf-8"))
e = d["plugins"][0]
ma, mi, pa = map(int, e["version"].split("."))
if re.fullmatch(r"\d+\.\d+\.\d+", arg): new = arg
elif arg == "minor": new = f"{ma}.{mi+1}.0"
elif arg == "patch": new = f"{ma}.{mi}.{pa+1}"
else: sys.exit("patch | minor | X.Y.Z 중 하나")
old, e["version"] = e["version"], new
json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open(path, "a").write("\n")
print(f"{old} → {new}")
PY
