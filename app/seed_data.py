"""Add sample movies, web shows and songs to the database."""

from app.database import get_connection, init_db
from app.media_factory import MediaFactory

# (media_type, title, release_year, genre)
SAMPLE_MEDIA = [
    ("movie", "The Hangover", 2009, "comedy"),
    ("movie", "The Shawshank Redemption", 1994, "drama"),
    ("movie", "Inception", 2010, "sci-fi"),
    ("movie", "Interstellar", 2014, "sci-fi"),
    ("web_show", "The Office", 2005, "comedy"),
    ("web_show", "The Crown", 2016, "drama"),
    ("web_show", "Stranger Things", 2016, "sci-fi"),
    ("web_show", "Breaking Bad", 2008, "thriller"),
    ("song", "Perfect", 2017, "romance"),
    ("song", "Someone Like You", 2011, "romance"),
    ("song", "Believer", 2017, "rock"),
    ("song", "Shape of You", 2017, "pop"),
]


def seed():
    """Insert the sample media. Items that already exist are skipped."""
    init_db()
    conn = get_connection()
    try:
        with conn:
            for media_type, title, year, genre in SAMPLE_MEDIA:
                media = MediaFactory.create(media_type, title, year, genre)
                conn.execute(
                    """INSERT OR IGNORE INTO media (media_type, title, release_year, genre)
                       VALUES (?, ?, ?, ?)""",
                    (media.media_type, media.title, media.release_year, media.genre),
                )
        total = conn.execute("SELECT COUNT(*) FROM media").fetchone()[0]
    finally:
        conn.close()
    print(f"Media in database: {total}")


if __name__ == "__main__":
    seed()
