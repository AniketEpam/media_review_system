import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import auth, database, favorites, media_queries, reviews
from app.media_factory import MediaFactory


class MediaReviewTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db_path = Path(folder.name) / "test.db"

        for patcher in (
            patch.object(database.get_connection, "__defaults__", (db_path,)),
            patch.object(database.init_db, "__defaults__", (db_path,)),
            patch.object(auth, "SESSION_FILE", Path(folder.name) / "session"),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

        database.init_db()
        conn = database.get_connection()
        with conn:
            conn.execute(
                "INSERT INTO media (media_type, title, release_year, genre) "
                "VALUES ('movie', 'Inception', 2010, 'sci-fi')"
            )
        conn.close()

        auth.register("alice", "secret1")
        self.user_id = auth.get_current_user()["id"]

    def test_factory(self):
        media = MediaFactory.create("movie", "Inception", 2010, "sci-fi")
        self.assertEqual(str(media), "[Movie] Inception (2010) - sci-fi")
        with self.assertRaises(ValueError):
            MediaFactory.create("podcast", "X", 2000, "drama")

    def test_login_and_logout(self):
        auth.logout()
        with self.assertRaises(auth.AuthError):
            auth.get_current_user()
        with self.assertRaises(auth.AuthError):
            auth.login("alice", "wrong-password")
        auth.login("alice", "secret1")
        self.assertEqual(auth.get_current_user()["username"], "alice")

    def test_review_and_top_rated(self):
        reviews.add_review(self.user_id, 1, "skip", "bad")
        reviews.add_review(self.user_id, 1, "perfection", "great")
        top = media_queries.top_rated()
        self.assertEqual((top[0]["score"], top[0]["total"]), (4, 1))

    def test_invalid_review(self):
        with self.assertRaises(ValueError):
            reviews.add_review(self.user_id, 1, "amazing", "x")
        with self.assertRaises(ValueError):
            reviews.add_review(self.user_id, 99, "skip", "x")

    def test_bulk_review(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "reviews.txt"
            path.write_text("1, go for it, nice\n99, skip, unknown\n")
            results = reviews.bulk_review(self.user_id, path)
        self.assertEqual([ok for ok, _ in results], [True, False])

    def test_search(self):
        self.assertEqual(media_queries.search("incep")[0]["title"], "Inception")
        self.assertEqual(media_queries.search("nothing"), [])

    def test_favorite(self):
        self.assertEqual(favorites.add_favorite(self.user_id, 1), "Inception")
        with self.assertRaises(ValueError):
            favorites.add_favorite(self.user_id, 99)


if __name__ == "__main__":
    unittest.main()
