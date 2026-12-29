"""Shared functions used by the Week 19 implementation.

DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2, 3 and 5 and CONTROLS §6.
Gates, null/alternative/direction: under the null leakage or reuse can give a false gain.
Under the alternative a broken join or collapsed fit can erase the planted gain.
Test each control in its own direction, exhaust the bank and preserve failures.
Verdict bands per arm, exhaustive: missing support holds that arm, a failed control
voids its dependent comparison, otherwise require independent verification before release.
"""
import os
from pathlib import Path


def under(root, rel):
    p=(root/rel).resolve()
    if not p.is_relative_to(root) or '..' in Path(rel).parts or Path(rel).is_absolute():
        raise ValueError('Outside archive')
    return p


def root():
    if os.name!='nt':
        raise RuntimeError('Workstation-only bind')
    return Path(os.environ['SOUNDING_LINE_DATA_ROOT']).resolve(strict=True)
