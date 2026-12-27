"""Ouverture: a chess trainer for Linux."""
import os
import sys

from .version import __version__  # noqa: F401

# python-chess is not in the Gentoo tree and only in the AUR on Arch, so a copy
# is bundled. An installed python-chess takes precedence.
try:
    import chess  # noqa: F401
except ImportError:
    sys.path.append(os.path.join(os.path.dirname(__file__), 'vendor'))
