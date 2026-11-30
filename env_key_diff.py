"""Compare two dotenv files by key without printing values by default."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

KEY_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=")


def parse_env(path: str | Path) -> dict[str, str]:
    """Read KEY=VALUE lines; comments and blank lines are ignored."""
    values: dict[str, str] = {}
    for lineno, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        match = KEY_RE.match(raw)
        if not match:
            raise ValueError(f"{path}:{lineno}: expected KEY=VALUE")
        key = match.group(1)
        value = raw[match.end() :].strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key] = value
    return values


def compare(left: dict[str, str], right: dict[str, str]) -> dict[str, list[str]]:
    """Return sorted added, removed and changed keys."""
    return {
        "added": sorted(right.keys() - left.keys()),
        "removed": sorted(left.keys() - right.keys()),
        "changed": sorted(
            key for key in left.keys() & right.keys() if left[key] != right[key]
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path, help="older .env file")
    parser.add_argument("right", type=Path, help="newer .env file")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument(
        "--show-values",
        action="store_true",
        help="include before/after values for changed keys (JSON only)",
    )
    args = parser.parse_args(argv)

    old, new = parse_env(args.left), parse_env(args.right)
    result = compare(old, new)
    if args.json:
        if args.show_values:
            result["changed_values"] = {
                key: [old[key], new[key]] for key in result["changed"]
            }
        print(json.dumps(result, indent=2))
    else:
        for label in ("added", "removed", "changed"):
            keys = result[label]
            print(f"{label}: {', '.join(keys) if keys else '-'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
