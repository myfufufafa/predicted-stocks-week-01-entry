"""Sandbox entrypoint: hand the bind file to the grader, nothing else.

The live book runs outside the sandbox (see bot.py). This program is
deliberately boring: it copies PREDICTED.json next to itself into
/output/PREDICTED.json byte for byte, so two runs always agree.
"""

import os
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [os.path.join(here, "PREDICTED.json"), "/bot/PREDICTED.json",
                  "PREDICTED.json"]
    source = next((p for p in candidates if os.path.exists(p)), None)
    if source is None:
        print("PREDICTED.json not found", file=sys.stderr)
        return 1
    os.makedirs("/output", exist_ok=True)
    with open(source, "rb") as fh:
        payload = fh.read()
    if not payload.strip():
        print("PREDICTED.json is empty", file=sys.stderr)
        return 1
    with open("/output/PREDICTED.json", "wb") as fh:
        fh.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
