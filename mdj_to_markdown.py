#!/usr/bin/env python3
"""Compatibility entry point for the existing CLI and converter imports."""

import sys
from pathlib import Path

_SKILL_DIR = Path(__file__).resolve().parent / 'skills' / 'staruml-mdj-export'
if str(_SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(_SKILL_DIR))

from scripts.mdj_export import convert, main, normalize, render

__all__ = ['convert', 'main', 'normalize', 'render']

if __name__ == '__main__':
    sys.exit(main())
