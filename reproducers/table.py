#!/usr/bin/env python3
# table.py <raw/findingN.jsonl>: one line per case and compiler; both runs of each value.
import json, sys, collections
g = collections.OrderedDict()
for l in open(sys.argv[1]):
    d = json.loads(l); sw = " ".join(f"{k}={v}" for k, v in d["env"].items() if k not in ("FTLC_MEMLOG", "FTLC_CACHE_DIR"))
    ex = " no-pack-builtin" if "-DGLZ_DISABLE_TYPE_PACK_ELEMENT" in d["opts"] else ""
    g.setdefault((d["label"], d["cc"] + ex + (" " + sw if sw else "")), []).append(d)
for (l, c), v in g.items():
    j = lambda k: " / ".join(str(d.get(k, "-")) for d in v)
    print(f"{l:22} {c:40} wall {j('wall'):14} cpu {j('cpu'):14} MB {j('mb'):14} size {v[0].get('size')} out {j('out') if len({d.get('out') for d in v}) > 1 else v[0].get('out')} {v[-1].get('mem', '')}"
          + ("" if all(d["rc"] == 0 for d in v) else f"  FAILED rc {j('rc')}: {v[-1].get('err', '')[:90]!r}"))
