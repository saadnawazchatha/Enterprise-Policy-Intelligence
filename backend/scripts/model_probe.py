"""Live contract probe; never opens the catalog or vector index."""

# Import config first so the normal backend dotenv settings are loaded.
from app import config  # noqa: F401

from app.qa.model import get_model, ModelUnavailable


BODY = "Submit test forms within 42 calendar days."

EXCERPTS = [
    {
        "ref": "E1",
        "title": "Fictional probe",
        "body": BODY,
        "heading": ["Standard rule"],
    }
]


def main():
    try:
        model = get_model()

        # Test a question covered by the supplied evidence.
        answer = model.draft(
            "When must I submit test forms?",
            EXCERPTS
        )

        if (
            answer.status != "answer"
            or len(answer.claims) != 1
            or answer.claims[0].ref != "E1"
            or answer.claims[0].quote != BODY
        ):
            raise ModelUnavailable(
                "Covered probe did not return the exact excerpt."
            )

        # Test a question not covered by the supplied evidence.
        absent = model.draft(
            "What is the company parking fee?",
            EXCERPTS
        )

        if absent.status != "no_answer" or absent.claims:
            raise ModelUnavailable(
                "Uncovered probe did not abstain."
            )

    except ModelUnavailable as exc:
        raise SystemExit(str(exc)) from exc

    print("LIVE MODEL PROBE PASSED")


if __name__ == "__main__":
    main()