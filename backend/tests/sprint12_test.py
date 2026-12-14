from rig import fixture, upload

import json
import os

from unittest.mock import patch

import httpx


with fixture() as api:
    from app.qa.model import (
        Settings,
        LocalChat,
        ModelUnavailable,
    )

    from app.policies.pipeline import setup, cycle
    from app.policies.vectors import store, indexed

    setup()

    pid, vid = upload(api)

    # Publish the temporary policy and record its vector manifest.
    with store() as client:
        cycle(client)

        before = indexed(client, "version_id", vid)

    rows = api.get(
        f"/api/sources/{pid}/{vid}"
    ).json()["passages"]

    body = next(
        r["body"]
        for r in rows
        if "45 calendar days" in r["body"]
    )

    excerpts = [
        {
            "ref": "E1",
            "title": "Expense Claims",
            "body": body,
        }
    ]

    seen = []

    # Simulate a compatible local LLM server.
    def mock(req):
        data = json.loads(req.content)

        # Verify that the supplied evidence remains unchanged.
        assert json.loads(
            data["messages"][1]["content"]
        )["excerpts"] == excerpts

        # Verify schema-constrained structured output.
        assert (
            data["response_format"]["type"]
            == "json_schema"
        )

        assert (
            data["response_format"]["json_schema"]["strict"]
            is True
        )

        schema = data["response_format"]["json_schema"]["schema"]

        # Reject unexpected fields in the draft.
        assert schema["additionalProperties"] is False

        # Reject unexpected fields in individual claims.
        assert (
            schema["$defs"]["Claim"]["additionalProperties"]
            is False
        )

        # Verify the required claim fields.
        assert set(
            schema["$defs"]["Claim"]["required"]
        ) == {
            "ref",
            "quote",
        }

        seen.append(
            (str(req.url), data["model"])
        )

        draft = {
            "status": "answer",
            "claims": [
                {
                    "ref": "E1",
                    "quote": body,
                }
            ],
        }

        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "content": json.dumps(draft)
                        },
                    }
                ]
            },
        )

    # Test the same evidence with two model configurations.
    for name, port in [
        ("model-a", 8080),
        ("model-b", 8081),
    ]:
        env = {
            "LLM_MODEL": name,
            "LLM_ENDPOINT": (
                f"http://127.0.0.1:{port}/v1/chat/completions"
            ),
            "LLM_CONTEXT_TOKENS": "8192",
            "LLM_MAX_TOKENS": "1024",
            "LLM_TIMEOUT_SECONDS": "180",
        }

        with patch.dict(os.environ, env):
            config = Settings.from_env()

            draft = LocalChat(
                config,
                httpx.MockTransport(mock)
            ).draft(
                "When should I file an expense?",
                excerpts
            )

            assert (
                draft.status == "answer"
                and draft.claims[0].quote == body
            )

    # Verify that both model configurations were used.
    assert seen == [
        (
            "http://127.0.0.1:8080/v1/chat/completions",
            "model-a",
        ),
        (
            "http://127.0.0.1:8081/v1/chat/completions",
            "model-b",
        ),
    ]

    # Verify that switching models did not alter
    # the existing vector index manifest.
    with store() as client:
        assert indexed(
            client,
            "version_id",
            vid
        ) == before

    # Verify model service failure handling.
    cfg = Settings(
        seen[0][0],
        "model-a",
        8192,
        1024,
        5
    )

    bad = httpx.MockTransport(
        lambda req: httpx.Response(503)
    )

    try:
        LocalChat(cfg, bad).draft(
            "question",
            excerpts
        )

    except ModelUnavailable:
        pass

    else:
        raise AssertionError(
            "Service failure became a draft."
        )

    # Reject external model endpoints.
    with patch.dict(
        os.environ,
        {
            "LLM_ENDPOINT":
                "https://example.com/v1/chat/completions"
        }
    ):
        try:
            Settings.from_env()

        except ModelUnavailable:
            pass

        else:
            raise AssertionError(
                "External endpoint allowed."
            )

    # Verify that contradictory abstention responses
    # never expose unrelated evidence.
    for status in ["no_answer", "clarify"]:

        def contradictory(req):
            draft = {
                "status": status,
                "claims": [
                    {
                        "ref": "E1",
                        "quote": body,
                    }
                ],
            }

            return httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "finish_reason": "stop",
                            "message": {
                                "content": json.dumps(draft)
                            },
                        }
                    ],
                },
            )

        result = LocalChat(
            cfg,
            httpx.MockTransport(contradictory)
        ).draft(
            "Unsupported or ambiguous question",
            excerpts
        )

        assert result.status == status
        assert result.claims == [], (
            "Abstention response exposed evidence."
        )

    print("ABSTENTION SAFEGUARD PASSED")

print("SPRINT 12 PASSED")