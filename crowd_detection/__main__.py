"""Allow running the package with ``python -m crowd_detection``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
