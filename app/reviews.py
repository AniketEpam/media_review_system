"""Add one review, or many reviews from a file using threads."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor

from app.database import get_connection
from app.observer import CacheObserver, FollowerObserver, ReviewSubject

review_subject = ReviewSubject()
review_subject.attach(CacheObserver())
review_subject.attach(FollowerObserver())

RATINGS = ("perfection", "go for it", "timepass", "skip")

def add_review(user_id, media_id, rating, comment):
    """Save a review. A second review of the same media replaces the first."""
    if rating not in RATINGS:
        raise ValueError(f"Rating must be one of: {', '.join(RATINGS)}")
    media_id = int(media_id)

    conn = get_connection()
    try:
        media = conn.execute("SELECT id FROM media WHERE id = ?", (media_id,)).fetchone()
        if media is None:
            raise ValueError(f"No media with id {media_id}.")
        with conn:
            conn.execute(
                """INSERT INTO reviews (user_id, media_id, rating, comment)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT (user_id, media_id)
                   DO UPDATE SET rating = excluded.rating, comment = excluded.comment""",
                (user_id, media_id, rating, comment),
            )
    finally:
        conn.close()
    review_subject.notify(media_id)

def read_review_file(file_name):
    """Read lines of 'media_id, rating, comment'. Return {media_id: line details}."""
    rows = {}
    with open(file_name, encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):
            if not line.strip() or line.lower().startswith("media_id"):
                continue
            parts = [part.strip().strip('"') for part in line.split(",", 2)]
            rows[parts[0]] = (number, parts)
    return rows


def bulk_review(user_id, file_name):
    rows = read_review_file(file_name)

    def submit(row):
        number, parts = row
        if len(parts) != 3:
            return False, f"Line {number}: expected media_id, rating, comment"
        try:
            add_review(user_id, *parts)
        except (ValueError, sqlite3.Error) as error:
            return False, f"Line {number}: {error}"
        return True, f"Line {number}: saved"

    with ThreadPoolExecutor(max_workers=5) as pool:
        return list(pool.map(submit, rows.values()))
