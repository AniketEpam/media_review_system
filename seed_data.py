"""Add sample movies, web shows and songs to the database."""

from app.database import get_connection, init_db
from app.media_factory import MediaFactory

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
    ("movie", "The Dark Knight", 2008, "action"),
    ("movie", "Forrest Gump", 1994, "drama"),
    ("movie", "The Matrix", 1999, "sci-fi"),
    ("movie", "Superbad", 2007, "comedy"),
    ("movie", "Titanic", 1997, "romance"),
    ("movie", "Se7en", 1995, "thriller"),
    ("web_show", "Friends", 1994, "comedy"),
    ("web_show", "Dark", 2017, "sci-fi"),
    ("web_show", "Sherlock", 2010, "thriller"),
    ("web_show", "The Boys", 2019, "action"),
    ("web_show", "Better Call Saul", 2015, "drama"),
    ("web_show", "Bridgerton", 2020, "romance"),
    ("song", "Bohemian Rhapsody", 1975, "rock"),
    ("song", "Blinding Lights", 2019, "pop"),
    ("song", "Numb", 2003, "rock"),
    ("song", "All of Me", 2013, "romance"),
    ("song", "Lose Yourself", 2002, "hip-hop"),
    ("song", "Levitating", 2020, "pop"),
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
