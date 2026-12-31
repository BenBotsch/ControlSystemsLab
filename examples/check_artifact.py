from hashlib import sha256
import json

def accept(blob, pinned):
    if len(blob) > 65536 or sha256(blob).hexdigest() != pinned["digest"]:
        raise ValueError("integrity")
    obj = json.loads(blob)
    if not isinstance(obj, dict):
        raise ValueError("shape")
    for key in ("producer", "schema", "partition"):
        if obj.get(key) != pinned[key]:
            raise ValueError(key)
    if obj.get("rights") != "synthetic-demo":
        raise ValueError("rights")
    return obj

demo = {"producer": "ControlSystemsLab", "schema": "portfolio.trace@1",
        "partition": "fixture", "rights": "synthetic-demo", "episode_id": "E01"}
blob = json.dumps(demo, sort_keys=True).encode()
allowed = {"producer": "ControlSystemsLab", "schema": "portfolio.trace@1",
           "partition": "fixture", "digest": sha256(blob).hexdigest()}
assert accept(blob, allowed)["episode_id"] == "E01"
for body, policy in [(blob + b" ", allowed), (blob, dict(allowed, schema="unknown")),
                     (blob, dict(allowed, partition="sealed"))]:
    try:
        accept(body, policy)
    except ValueError:
        continue
    raise AssertionError("unexpected import")
