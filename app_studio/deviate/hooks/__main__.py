"""Shell entry: python3 -m app_studio.deviate.hooks <hook> [payload.json]."""
import sys

from . import _main

raise SystemExit(_main(sys.argv[1:]))
