#!/usr/bin/env python3
"""Compatibility entry point for the original scripts path."""

import sys

if __package__:
    from .mdj_export import convert, main, normalize, render
else:
    from mdj_export import convert, main, normalize, render

__all__ = ['convert', 'main', 'normalize', 'render']

if __name__ == '__main__':
    sys.exit(main())
