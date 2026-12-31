"""Makes ``python -m bmac`` do the same as ``bmac``."""

from __future__ import annotations

import sys

from bmac.cli import main

if __name__ == "__main__":
    sys.exit(main())
