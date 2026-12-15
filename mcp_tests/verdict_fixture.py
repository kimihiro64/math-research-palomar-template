"""Emit synthetic transport receipts in offline tests only. Never a proof verifier."""

import json
import sys
from pathlib import Path

if __name__ == "__main__":
    file, receipt = sys.argv[1:]
    if Path(file).read_bytes() != b"-- uses note #42\n-- synthetic transport fixture\n":
        raise SystemExit(1)
    Path(receipt).write_text(
        json.dumps(
            {"file": file, "verdict": "accepted", "prerequisite": "reductions/example.R2.lean"}
        ),
        encoding="utf-8",
    )
