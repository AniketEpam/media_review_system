import argparse
import sys
from getpass import getpass

from app.database import init_db
from app import auth, favorites, reviews, media_queries
from app.media_factory import MediaFactory

def describe(row):
    media = MediaFactory.create(
        row["media_type"], row["title"], row["release_year"], row["genre"], row["id"]
    )
    return f"{media.id}. {media}"

def main():
    parser = argparse.ArgumentParser(description="Media Review System")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--register", metavar="USERNAME", help="create an account")
    group.add_argument("--login", metavar="USERNAME", help="login")
    group.add_argument("--logout", action="store_true", help="logout")
    group.add_argument("--whoami", action="store_true", help="check current user")
    group.add_argument("--review", nargs=3, metavar=("MEDIA_ID", "RATING", "COMMENT"), help="add or update a review")
    group.add_argument("--bulk-review", metavar="FILE", help="add review from txt file")
    group.add_argument("--favorite", type=int, metavar="MEDIA_ID", help="like a media item")
    group.add_argument("--list", action="store_true", help="view all media")
    group.add_argument("--search", metavar="TITLE", help="search media by title")
    group.add_argument("--top-rated",
    action="store_true", help="show the best rated media")
    group.add_argument("--recommend", type=int, metavar="USER_ID", help="get recommendation based on user id")

    args = parser.parse_args()
    init_db()
    try:
        if args.register is not None:
            auth.register(args.register, getpass("Password: "))
            print(f"Registered and logged in as: {args.register}")
        elif args.login is not None:
            auth.login(args.login, getpass("Password: "))
            print(f"Logged in as: {args.login}")
        elif args.logout:
            auth.logout()
            print("Logged out")
        elif args.whoami:
            user = auth.get_current_user()
            print(f"{user['username']} (user id {user['id']})")
        elif args.review is not None:
            reviews.add_review(auth.get_current_user()["id"], *args.review)
            print("Review taken")
        elif args.bulk_review is not None:
            user = auth.get_current_user()
            results = reviews.bulk_review(user["id"], args.bulk_review)
            for _, message in results:
                print(message)
            print(f"Saved {sum(ok for ok, _ in results)} of {len(results)} review(s).")
        elif args.favorite is not None:
            title = favorites.add_favorite(auth.get_current_user()["id"], args.favorite)
            print(f"{title} is in your favorites")
        elif args.list:
            media = media_queries.list()
            for i in media:
                print(f"{describe(i)}")
            if not media:
                print("No media found")
        elif args.search is not None:
            media = media_queries.search(args.search)
            for i in media:
                print(describe(i))
            if not media:
                print("Media not found")
        elif args.top_rated:
            top = media_queries.top_rated()
            for row in top:
                print(f"{describe(row)} | {row['score']:.1f}/4 from {row['total']} review(s)")
            if not top:
                print("No reviews yet.")
        elif args.recommend is not None:
            if args.recommend != auth.get_current_user()["id"]:
                raise ValueError("You can only see your own recommendations.")
            recs = media_queries.recommendations(args.recommend)
            for row in recs:
                print(f"{describe(row)} | {row['score']:.1f}/4")
            if not recs:
                print("No recommendations found")

    except (auth.AuthError, ValueError, OSError) as error:
        print(error)
        sys.exit(1)

if __name__ == "__main__":
    main()

