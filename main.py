from __future__ import annotations

import argparse
import logging
import sys
from logging import Logger

from navidrome import NavidromeSource
from syncrunner import SyncRunner

LOG: Logger = logging.getLogger("nav2fmps")

# ===========================================================================
# CONFIG - edit these seven lines, then run with no arguments from cron
# ===========================================================================
NAVIDROME_DB = ""
WORKERS = 4
LIBRARY_PATH = ""
# ===========================================================================


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Write Navidrome star ratings into audio files as FMPS_Rating.",
    )
    p.add_argument("--db", default=NAVIDROME_DB, help="Navidrome SQLite DB")
    p.add_argument("--workers", type=int, default=WORKERS, help="I/O threads (<=8)")
    p.add_argument("--limit", type=int, default=0, help="cap files this run")
    p.add_argument("--dry-run", action="store_true", help="report, write nothing")
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("-d", "--daily", action="store_true")

    p.add_argument(
        "-w", "--written", action="store_true", help="filter in writes for report"
    )
    p.add_argument(
        "-m", "--missing", action="store_true", help="filter in missing for report"
    )
    p.add_argument(
        "-p", "--present", action="store_true", help="filter in present for report"
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(message)s",
        stream=sys.stderr,
    )

    reports = []
    if args.written:
        reports.append("written")
    if args.missing:
        reports.append("missing")
    if args.present:
        reports.append("present")

    print("DRY", args.dry_run)

    runner = SyncRunner(
        navidrome=NavidromeSource(args.db, LIBRARY_PATH, args.daily),
        workers=args.workers,
        logger=LOG,
        limit=args.limit,
        report_filters=reports,
        dry_run=args.dry_run,
    )
    try:
        return runner.run()
    except KeyboardInterrupt:
        LOG.warning("interrupted")
        return 130


if __name__ == "__main__":
    sys.exit(main())
