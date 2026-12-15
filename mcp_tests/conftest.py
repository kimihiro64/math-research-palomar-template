"""Keep the optional SDK out of the template generator's standard-library path."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".research"))
