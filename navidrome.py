import sqlite3
from dataclasses import dataclass


class NavidromeSource:
    """Reads ratings from annotation joined to media_file (read-only)."""

    SQL = """
        SELECT mf.id, mf.path, a.rating
          FROM annotation AS a
          JOIN media_file AS mf ON mf.id = a.item_id
         WHERE 
           a.item_type = 'media_file'
           AND a.rating > 0
    """

    def __init__(self, db_path: str, library_path: str, is_daily: bool) -> None:
        self.db_path = db_path
        self.library_path = library_path
        self.is_daily = is_daily

    def tracks(self) -> list[Track]:
        con = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True, timeout=15)

        query = self.SQL
        if self.is_daily:
            query += " AND a.rated_at IS NOT NULL AND a.rated_at >= datetime('now', '-2 days')"

        try:
            rows = con.execute(query).fetchall()
        finally:
            con.close()
        return [
            Track(id, self._file_path(path), int(rating))
            for id, path, rating in rows
            if rating
        ]

    def _file_path(self, path: str) -> str:
        return self.library_path.rstrip("/") + "/" + path.lstrip("/")


@dataclass(frozen=True, slots=True)
class Track:
    media_id: str
    path: str
    rating: int

    @property
    def str_rating(self) -> str:
        """1 star -> '0.2' ... 5 stars -> '1.0'."""
        return f"{self.rating / 5:.1f}"
