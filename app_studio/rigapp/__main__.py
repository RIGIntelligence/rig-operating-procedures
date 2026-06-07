"""`python3 -m app_studio.rigapp ...` — clean module entrypoint (mirrors the `rigapp` script)."""
import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
