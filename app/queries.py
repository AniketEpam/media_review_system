from app.database import get_connection
from app.cache import set_cache, get_cache
import time

def list():
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM media ORDER BY media_type, id, release_year, title"
        ).fetchall()
    finally:
        conn.close()

def search(title):
    """Find media whose title contains the given text."""
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM media WHERE title LIKE ? ORDER BY title",
            (f"%{title}%",),
        ).fetchall()
    finally:
        conn.close()

def top_rated():
    start = time.perf_counter()
    cached = get_cache("top-rated")
    if cached is not None:
        elapsed = (time.perf_counter()-start) * 1000
        print(f"Redis cache hit: {elapsed:.2f}ms")
        return cached
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT media.*,
                      AVG(CASE reviews.rating
                              WHEN 'perfection' THEN 4
                              WHEN 'go for it' THEN 3
                              WHEN 'timepass' THEN 2
                              ELSE 1
                          END) AS score,
                      COUNT(*) AS total
               FROM media JOIN reviews ON reviews.media_id = media.id
               GROUP BY media.id
               ORDER BY score DESC, total DESC, media.title
               LIMIT 10"""
        ).fetchall()
    finally:
        conn.close()

    result = [dict(row) for row in rows]
    set_cache("top-rated", result)
    elapsed = (time.perf_counter()-start) * 1000
    print(f"SQLite cache miss: {elapsed:.2f}ms")
    return result

def recommendations(user_id):
    """Well rated media, in the genres of your favorites, that you have not reviewed."""
    conn = get_connection()
    try:
        return conn.execute(
            """SELECT media.*,
                      AVG(CASE reviews.rating
                            WHEN 'perfection' THEN 4
                            WHEN 'go for it' THEN 3
                            WHEN 'timepass' THEN 2
                            ELSE 1
                        END) AS score
               FROM media JOIN reviews ON reviews.media_id = media.id
               WHERE media.genre IN (
                    SELECT media.genre
                    FROM favorites JOIN media ON
                    favorites.media_id = media.id
                    WHERE favorites.user_id = ?)
                   AND media.id NOT IN(
                   SELECT media_id FROM reviews where user_id = ?)
               GROUP BY media_id
               HAVING score >= 3
               ORDER BY media.media_type, score DESC, media.title""",
            (user_id, user_id),
        ).fetchall()
    finally:
        conn.close()

def media_reviews(media_id):
    key = f"reviews: {media_id}"
    cached = get_cache(key)
    if cached is not None:
        return cached
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT users.username, reviews.rating, reviews.comment
               FROM reviews JOIN users ON users.id = reviews.user_id
               WHERE reviews.media_id = ?
               ORDER BY reviews.id""",
               (media_id, )
        ).fetchall()
    finally:
        conn.close()
    result = [dict(row) for row in rows]
    set_cache(key, result)
    return result

