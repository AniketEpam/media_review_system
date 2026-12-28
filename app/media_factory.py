import sqlite3

from app.database import get_connection

class Media:
    media_type = ""  # value stored in the database
    label = ""       # name shown to the user

    def __init__(self, title, release_year, genre, media_id=None):
        self.id = media_id
        self.title = title
        self.release_year = release_year
        self.genre = genre

    def __str__(self):
        return f"[{self.label}] {self.title} ({self.release_year}) - {self.genre}"


class Movie(Media):
    media_type = "movie"
    label = "Movie"


class WebShow(Media):
    media_type = "web_show"
    label = "Web Show"


class Song(Media):
    media_type = "song"
    label = "Song"


class MediaFactory:
    types = {cls.media_type: cls for cls in (Movie, WebShow, Song)}

    @staticmethod
    def create(media_type, title, release_year, genre, media_id=None):
        """Return the object that matches media_type."""
        if media_type not in MediaFactory.types:
            raise ValueError(f"Unknown media type: {media_type}")
        media_class = MediaFactory.types[media_type]
        return media_class(title, release_year, genre, media_id)


