"""pytest 共用夹具：仓库根加入 sys.path，读取套件与用例集。"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.suite_config import load_suite, read_cases  # noqa: E402


@pytest.fixture(scope="session")
def suite():
    return load_suite()


@pytest.fixture(scope="session")
def cases():
    return read_cases()


@pytest.fixture(scope="session")
def case_by_id(cases):
    return {c["id"]: c for c in cases}
