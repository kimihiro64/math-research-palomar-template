"""Test process that leaves an observable marker if its descendant escapes cleanup."""

import subprocess
import sys
import time
from pathlib import Path

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "grandchild":
        Path("ready").write_text("ready")
        time.sleep(2.3)
        Path("escaped").write_text("still running")
    elif mode == "parent":
        subprocess.run([sys.executable, __file__, "grandchild"], check=True)
    elif mode == "fail":
        raise SystemExit(17)
    elif mode == "verbose":
        print("x" * 100000)
        print("terminal")
