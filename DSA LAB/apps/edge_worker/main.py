"""AIGuard edge worker — Milestone 0 idle stub.

No OpenCV, YOLO, or camera adapters. Ingest + AI pipeline begin in M2/M3.
Set AIGUARD_EDGE_ONCE=1 to exit after one log (CI / smoke).
"""

from __future__ import annotations

import logging
import os
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [edge_worker] %(message)s",
)
logger = logging.getLogger("edge_worker")


def main() -> None:
    once = os.getenv("AIGUARD_EDGE_ONCE", "0") == "1"
    logger.info("AIGuard edge_worker M0 skeleton — no CV yet (M2/M3 deferred)")
    if once:
        return
    while True:
        time.sleep(30)
        logger.info("edge_worker idle (M0) — waiting for M2 Camera Manager")


if __name__ == "__main__":
    main()
