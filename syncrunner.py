import os
from collections import Counter
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from logging import Logger
from pathlib import Path

import mutagen

from navidrome import NavidromeSource, Track
from taggers.ApeTagger import ApeTagger
from taggers.AsfTagger import AsfTagger
from taggers.Id3Tagger import Id3Tagger
from taggers.Mp4Tagger import Mp4Tagger
from taggers.tagger import Tagger
from taggers.XiphTagger import XiphTagger


class Status(str, Enum):
    WRITTEN = "written"
    PRESENT = "present"
    CHANGED = "changed-skipped"
    MISSING = "missing"
    NO_TAG_SUPPORT = "no-tag-support"
    UNRECOGNISED = "unrecognised"
    NO_ACCESS = "permission-denied"
    ERROR = "error"


UNTAGGABLE = frozenset(
    {".aac", ".adts", ".adif", ".mp2", ".mp1", ".m4p", ".mid", ".midi"}
)

_ID3, _VORBIS_T, _MP4, _APE, _ASF = (
    Id3Tagger(),
    XiphTagger(),
    Mp4Tagger(),
    ApeTagger(),
    AsfTagger(),
)

SUFFIX_MAP: dict[str, Tagger] = {
    ".mp3": _ID3,
    ".wav": _ID3,
    ".aiff": _ID3,
    ".aif": _ID3,
    ".aifc": _ID3,
    ".dsf": _ID3,
    #
    ".flac": _VORBIS_T,
    ".ogg": _VORBIS_T,
    ".oga": _VORBIS_T,
    ".opus": _VORBIS_T,
    ".spx": _VORBIS_T,
    #
    ".m4a": _MP4,
    ".mp4": _MP4,
    ".m4b": _MP4,
    ".m4r": _MP4,
    ".alac": _MP4,
    #
    ".wma": _ASF,
    ".asf": _ASF,
    #
    ".wv": _APE,
    ".ape": _APE,
    ".mpc": _APE,
}


class SyncRunner:
    def __init__(
        self,
        navidrome: NavidromeSource,
        workers: int,
        logger: Logger,
        limit: int = 0,
        report_filters: list[str] = [],
        dry_run: bool = True,
    ) -> None:
        self.navidrome = navidrome
        self.workers = max(1, workers)
        self.limit = limit
        self.report_filters = report_filters
        self.logger = logger

        self.counts: Counter[Status] = Counter()
        self.syncer = FileSyncer(dry_run=dry_run)

    def run(self) -> int:
        # Get all or latest tracks from Navidrome
        tracks = self.navidrome.tracks()
        self.logger.info(f"{len(tracks)} rated track(s) in Navidrome")

        # Validate they exist
        valid_tracks = self._valid_tracks(tracks)
        if self.limit:
            valid_tracks = valid_tracks[: self.limit]
        self.logger.info("%d file(s) to inspect", len(valid_tracks))

        results: list[Result] = []
        if valid_tracks:
            with ThreadPoolExecutor(max_workers=self.workers) as pool:
                for res in pool.map(self.syncer.process, valid_tracks):
                    self.counts[res.status] += 1
                    results.append(res)
                    if res.status in (Status.ERROR, Status.NO_ACCESS):
                        self.logger.warning(
                            "%s: %s (%s)",
                            res.status.value,
                            res.track.path,
                            res.detail,
                        )

        if results:
            self.logger.debug("state entries updated: %d", len(results))

        self._summarize()
        self._report(results)
        return 1 if (self.counts[Status.ERROR] or self.counts[Status.NO_ACCESS]) else 0

    def _valid_tracks(self, tracks: list[Track]) -> list[Track]:
        valid: list[Track] = []
        for track in tracks:
            try:
                os.stat(track.path)
            except OSError:
                self.counts[Status.MISSING] += 1
                continue

            valid.append(track)
        return valid

    def _summarize(self) -> None:
        total = sum(self.counts.values())
        parts = ", ".join(
            f"{k.value}={v}"
            for k, v in sorted(self.counts.items(), key=lambda kv: kv[0].value)
            if v
        )
        self.logger.info("%d file(s) handled: %s", total, parts or "nothing to do")

    def _report(self, results: Iterable[Result]) -> None:
        for res in results:
            if res.status.value in self.report_filters:
                self.logger.info("[%s]: %s", res.status.value, res.detail)


class FileSyncer:
    def __init__(self, dry_run: bool) -> None:
        self.dry_run: bool = dry_run

    def process(self, track: Track) -> Result:
        path = track.path
        if not os.path.isfile(path):
            return Result(track, Status.MISSING)

        suffix = Path(path).suffix.lower()
        if suffix in UNTAGGABLE:
            return Result(track, Status.NO_TAG_SUPPORT, suffix)

        try:
            audio = mutagen.File(path)
        except PermissionError as exc:
            return Result(track, Status.NO_ACCESS, _short(exc))
        except Exception as exc:
            return Result(track, Status.ERROR, _short(exc))

        if audio is None:
            return Result(track, Status.UNRECOGNISED, suffix)

        tagger = SUFFIX_MAP.get(suffix)
        if tagger is None:
            return Result(track, Status.NO_TAG_SUPPORT, suffix)

        try:
            existing = tagger.read(audio)
        except Exception as exc:
            return Result(track, Status.ERROR, _short(exc))

        if existing is not None:
            if existing == track.str_rating:
                return Result(
                    track,
                    Status.PRESENT,
                    self._message_format(tagger, track, existing),
                )
            if self.dry_run:
                return Result(
                    track,
                    Status.CHANGED,
                    f"{self._message_format(tagger, track, existing)} dry run",
                )

        if self.dry_run:
            return Result(
                track,
                Status.WRITTEN,
                f"{self._message_format(tagger, track, existing)} dry run",
            )

        try:
            tagger.write(audio, track.str_rating)
            audio.save()
        except PermissionError as exc:
            return Result(track, Status.NO_ACCESS, _short(exc))
        except Exception as exc:
            return Result(track, Status.ERROR, _short(exc))

        return Result(
            track, Status.WRITTEN, self._message_format(tagger, track, existing)
        )

    def _message_format(self, tagger, track, rating: str | None = "") -> str:
        return f"[{tagger.name}] {track.path} | {rating} => {track.str_rating}"


@dataclass(frozen=True, slots=True)
class Result:
    track: Track
    status: Status
    detail: str = ""


def _short(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"[:160]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
