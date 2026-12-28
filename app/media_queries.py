from app.database import get_connection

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
    return result




