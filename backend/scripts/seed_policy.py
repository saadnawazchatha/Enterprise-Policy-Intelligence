import argparse

from pathlib import Path

from app.policies.database import (
    initialize_policy_database,
)

from app.policies.service import create_policy


def main():
    """Create a local test policy and its pending version."""

    parser = argparse.ArgumentParser(
        description="Create a test policy in the local catalog."
    )

    parser.add_argument(
        "file",
        help="Path to the original policy document.",
    )

    parser.add_argument(
        "--title",
        required=True,
        help="Title of the policy.",
    )

    parser.add_argument(
        "--description",
        default=None,
        help="Optional policy description.",
    )

    args = parser.parse_args()

    source_path = Path(args.file).resolve()

    if not source_path.is_file():
        parser.error("The specified file does not exist.")

    initialize_policy_database()

    # Open the original document in binary mode.
    with source_path.open("rb") as source:

        policy = create_policy(
            title=args.title,
            description=args.description,
            original_filename=source_path.name,
            source=source,
        )

    print("\nPolicy stored successfully.")
    print("=" * 50)

    print(
        policy.model_dump_json(indent=4)
    )


if __name__ == "__main__":
    main()