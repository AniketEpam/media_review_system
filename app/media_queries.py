from app.database import get_connection

def list():
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM media ORDER BY media_type, id, release_year, title"
        ).fetchall()
    finally:
        conn.close()




