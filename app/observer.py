"""Observer pattern, favorite media and new-review alerts."""

from app.cache import delete_cache
from app.database import get_connection

class CacheObserver:
    """Removes old cached data when a review is saved."""

    def update(self, media_id):
        delete_cache("top-rated", f"reviews:{media_id}")


class FollowerObserver:
    """Tells the reviewer that followers of this media will be alerted."""

    def update(self, media_id):
        conn = get_connection()
        try:
            count = conn.execute(
                "SELECT COUNT(*) FROM favorites WHERE media_id = ?", (media_id,)
            ).fetchone()[0]
        finally:
            conn.close()
        if count:
            print(f"Media {media_id}: {count} follower(s) of this media.")


class ReviewSubject:
    """Keeps a list of observers and informs them about a new review."""

    def __init__(self):
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def notify(self, media_id):
        for observer in self.observers:
            observer.update(media_id)

def get_alerts(user_id):
    """Count the unseen reviews for each favorite media of this user."""
    conn = get_connection()
    try:
        return conn.execute(
            """SELECT media.id, media.title, COUNT(*) AS total
               FROM favorites
               JOIN media ON media.id = favorites.media_id
               JOIN reviews ON reviews.media_id = favorites.media_id
               WHERE favorites.user_id = ?
                 AND reviews.user_id != favorites.user_id
                 AND reviews.id > favorites.last_seen_review_id
               GROUP BY media.id""",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()


def read_notifications(user_id, media_id):
    """Return the new reviews of a favorite media and mark them as seen."""
    conn = get_connection()
    try:
        favorite = conn.execute(
            "SELECT last_seen_review_id FROM favorites WHERE user_id = ? AND media_id = ?",
            (user_id, media_id),
        ).fetchone()
        if favorite is None:
            raise ValueError(
                f"Media {media_id} is not in your favorites. Use --favorite {media_id} first."
            )

        new_reviews = conn.execute(
            """SELECT reviews.id, users.username, reviews.rating, reviews.comment
               FROM reviews JOIN users ON users.id = reviews.user_id
               WHERE reviews.media_id = ? AND reviews.user_id != ? AND reviews.id > ?
               ORDER BY reviews.id""",
            (media_id, user_id, favorite["last_seen_review_id"]),
        ).fetchall()

        if new_reviews:
            with conn:
                conn.execute(
                    """UPDATE favorites SET last_seen_review_id = ?
                       WHERE user_id = ? AND media_id = ?""",
                    (new_reviews[-1]["id"], user_id, media_id),
                )
        return new_reviews
    finally:
        conn.close()
