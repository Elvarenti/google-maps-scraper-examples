"""Check the n8n workflow templates in this folder before publishing them.

Usage: python3 n8n/validate_templates.py [file.json ...]
"""

import json
import re
import sys
from pathlib import Path

REQUIRED_KEYS = {"name", "nodes", "connections", "settings", "meta"}
STICKY = "n8n-nodes-base.stickyNote"
WIDE_NODES = {"@n8n/n8n-nodes-langchain.agent": 260}
NODE_SIZE = 100
LABEL_GAP_X, LABEL_GAP_Y = 20, 40
SECRET_PATTERNS = [
    re.compile(r"maps_[A-Za-z0-9]{16,}"),
    re.compile(r"docs\.google\.com/spreadsheets/d/"),
    re.compile(r"xox[abp]-[A-Za-z0-9-]+"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
]


def boxes_overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def contains(outer, inner):
    return outer[0] <= inner[0] and outer[1] <= inner[1] and inner[2] <= outer[2] and inner[3] <= outer[3]


def node_box(node):
    x, y = node["position"]
    return (x, y, x + WIDE_NODES.get(node["type"], NODE_SIZE), y + NODE_SIZE)


def sticky_box(node):
    x, y = node["position"]
    return (x, y, x + node["parameters"]["width"], y + node["parameters"]["height"])


def validate(path):
    errors = []
    text = path.read_text(encoding="utf-8")
    try:
        wf = json.loads(text)
    except json.JSONDecodeError as exc:
        return [f"invalid JSON: {exc}"]

    missing = REQUIRED_KEYS - wf.keys()
    if missing:
        errors.append(f"missing top-level keys: {sorted(missing)}")
    nodes = wf.get("nodes", [])
    names = [n["name"] for n in nodes]
    ids = [n["id"] for n in nodes]
    for label, values in (("name", names), ("id", ids)):
        dupes = sorted({v for v in values if values.count(v) > 1})
        if dupes:
            errors.append(f"duplicate node {label}s: {dupes}")
    by_name = {n["name"]: n for n in nodes}

    connected = set()
    for source, outputs in wf.get("connections", {}).items():
        if source not in by_name:
            errors.append(f"connection source not in nodes: {source!r}")
        connected.add(source)
        for kind, branches in outputs.items():
            for branch in branches:
                for target in branch:
                    if target["node"] not in by_name:
                        errors.append(f"connection target not in nodes: {source!r} -> {target['node']!r}")
                    if target["type"] != kind:
                        errors.append(f"connection type mismatch on {source!r}: {kind} vs {target['type']}")
                    connected.add(target["node"])

    regular = [n for n in nodes if n["type"] != STICKY]
    stickies = [n for n in nodes if n["type"] == STICKY]
    if not stickies:
        errors.append("no sticky notes: templates must document setup on the canvas")
    for node in regular:
        if node["name"] not in connected:
            errors.append(f"node is not connected: {node['name']!r}")
        if "credentials" in node:
            errors.append(f"node ships credentials, remove them: {node['name']!r}")
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"looks like a real secret or private ID: /{pattern.pattern}/")

    footprints = {
        n["name"]: (lambda b: (b[0] - LABEL_GAP_X, b[1], b[2] + LABEL_GAP_X, b[3] + LABEL_GAP_Y))(node_box(n))
        for n in regular
    }
    for i, a in enumerate(regular):
        for b in regular[i + 1:]:
            if boxes_overlap(footprints[a["name"]], footprints[b["name"]]):
                errors.append(f"nodes overlap: {a['name']!r} and {b['name']!r}")
    for i, a in enumerate(stickies):
        for b in stickies[i + 1:]:
            if boxes_overlap(sticky_box(a), sticky_box(b)):
                errors.append(f"sticky notes overlap: {a['name']!r} and {b['name']!r}")
    for node in regular:
        box = node_box(node)
        for sticky in stickies:
            area = sticky_box(sticky)
            if boxes_overlap(area, box) and not contains(area, box):
                errors.append(f"node straddles a sticky note edge: {node['name']!r} / {sticky['name']!r}")
    return errors


def main(argv):
    files = [Path(p) for p in argv] or sorted(Path(__file__).parent.glob("*.json"))
    failed = False
    for path in files:
        errors = validate(path)
        failed = failed or bool(errors)
        print(f"{'FAIL' if errors else 'ok  '} {path.name}")
        for error in errors:
            print(f"     - {error}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
