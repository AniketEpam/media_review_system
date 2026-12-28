import argparse
import sys
from getpass import getpass

from app.database import init_db
from app import auth

def main():
    parser = argparse.ArgumentParser(description="Media Review System")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--register", metavar="USERNAME", help="create an account")
    group.add_argument("--login", metavar="USERNAME", help="login")
    group.add_argument("--logout", action="store_true", help="logout")
    group.add_argument("--whoami", action="store_true", help="check current user")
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
        elif args.whoami is not None:
            user = auth.get_current_user()
            print(f"{user['username']} (user id {user['id']})")

    except (auth.AuthError, ValueError, OSError) as error:
        print(error)
        sys.exit(1)

if __name__ == "__main__":
    main()

