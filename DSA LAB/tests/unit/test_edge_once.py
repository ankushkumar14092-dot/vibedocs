"""M0 smoke: edge worker exits cleanly when AIGUARD_EDGE_ONCE=1."""

from __future__ import annotations

import os

from edge_worker.main import main


def test_edge_once_exits(monkeypatch) -> None:
    monkeypatch.setenv("AIGUARD_EDGE_ONCE", "1")
    assert os.getenv("AIGUARD_EDGE_ONCE") == "1"
    main()  # must return without hanging
