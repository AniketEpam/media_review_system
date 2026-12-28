from app.database import get_connection

def add_favorite(user_id, media_id):
    """Follow a media item. Only reviews added from now on create alerts."""
    conn = get_connection()
    try:
        media = conn.execute(
            "SELECT title FROM media WHERE id = ?", (media_id,)
        ).fetchone()
        if media is None:
            raise ValueError(f"No media with id {media_id}.")
        with conn:
            conn.execute(
                """INSERT OR IGNORE INTO favorites (user_id, media_id, last_seen_review_id)
                   VALUES (?, ?, (SELECT COALESCE(MAX(id), 0) FROM reviews))""",
                (user_id, media_id),
            )
    finally:
        conn.close()
    return media["title"]


