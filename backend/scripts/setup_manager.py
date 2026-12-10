from getpass import getpass

from dotenv import set_key

from app.config import (
    ENV_FILE,
    MANAGER_USERNAME,
)

from app.auth.security import hash_password


def main():
    """Configure the single manager account securely."""

    if not ENV_FILE.is_file():
        print("Error: backend/.env does not exist.")
        return

    print("=" * 50)
    print("Enterprise Policy Intelligence")
    print("Manager Account Setup")
    print("=" * 50)

    print(f"\nManager username: {MANAGER_USERNAME}")
    print("Running this script replaces the existing password.")

    # Hide password input from the terminal.
    password = getpass("\nEnter manager password: ")
    confirmation = getpass("Confirm manager password: ")

    if not 12 <= len(password) <= 256:
        print("Error: Password must contain 12–256 characters.")
        return

    if password != confirmation:
        print("Error: Passwords do not match.")
        return

    # Generate an Argon2id password hash.
    password_hash = hash_password(password)

    # Store only the hash in the local environment file.
    set_key(
        str(ENV_FILE),
        "MANAGER_PASSWORD_HASH",
        password_hash,
    )

    print("\nManager account configured successfully.")
    print("Password hash saved to backend/.env.")
    print("Restart the backend to apply the new credentials.")


if __name__ == "__main__":
    main()