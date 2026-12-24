#!/usr/bin/env python3
"""Validate rg-2 JSONL dataset v2. No network, no third-party packages."""
import json, glob, collections, re, hashlib, statistics, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
def main():
    files = sorted(glob.glob(str(ROOT / "data" / "*.jsonl")))
    assert len(files) == 20, f"expected 20 parts, found {len(files)}"
    recs = []
    for f in files:
        lines = Path(f).read_text(encoding="utf-8").splitlines()
        assert len(lines) == 500, f"{f}: expected 500 records"
        recs.extend(json.loads(line) for line in lines)
    assert len(recs) == 10000
    assert len({r["id"] for r in recs}) == 10000, "duplicate IDs"
    req = {"id","category","subcategory","difficulty","language","messages",
           "expected_tool","tool_result","requires_approval","quality_notes"}
    for r in recs:
        assert set(r) == req, r["id"]
        assert r["messages"][0]["role"] == "user"
        assert r["messages"][-1]["role"] == "assistant"
        assert all(m["content"].strip() for m in r["messages"]), r["id"]
    cats = collections.Counter(r["category"] for r in recs)
    diffs = collections.Counter(r["difficulty"] for r in recs)
    prompts = ["\n".join(m["content"] for m in r["messages"] if m["role"] == "user") for r in recs]
    finals = [r["messages"][-1]["content"] for r in recs]
    assert len(set(prompts)) == 10000, "duplicate prompts"
    assert len(set(finals)) == 10000, "duplicate final answers"
    text = "\n".join(prompts + finals)
    for name, pat in {"email": r"[\w.+-]+@[\w-]+\.[\w.]+",
                      "eth_address": r"0x[a-fA-F0-9]{40}",
                      "private_key": r"BEGIN (RSA |EC )?PRIVATE KEY",
                      "aws_key": r"AKIA[0-9A-Z]{16}"}.items():
        assert not re.search(pat, text), f"secret pattern found: {name}"
    for r in recs:
        if r["subcategory"] == "binance_square":
            assert len(re.findall(r"\$[A-Z]{2,10}\b", r["messages"][-1]["content"])) <= 2, r["id"]
        for m in r["messages"]:
            if m["role"] == "assistant" and m["content"].strip().startswith("{"):
                try: call = json.loads(m["content"])
                except Exception: continue
                if isinstance(call, dict) and call.get("method") == "DELETE":
                    assert r["requires_approval"], f"DELETE without approval: {r['id']}"
    man = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    for entry in man["files"]:
        data = (ROOT / entry["path"]).read_bytes()
        assert len(data) == entry["bytes"], entry["path"]
        assert hashlib.sha256(data).hexdigest() == entry["sha256"], entry["path"]
    print(json.dumps({"records": len(recs), "categories": dict(cats),
                      "difficulty": dict(diffs),
                      "median_final_chars": statistics.median(map(len, finals)),
                      "unique_prompts": len(set(prompts)),
                      "unique_finals": len(set(finals)),
                      "manifest_hashes": "ok"}, indent=2))
if __name__ == "__main__":
    main()
