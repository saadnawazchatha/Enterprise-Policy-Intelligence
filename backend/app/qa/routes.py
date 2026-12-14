"""Reader retrieval endpoint; no management login is required."""

import logging

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field, field_validator

from app.policies.access import IndexBusy
from .retrieval import LibraryChanged, retrieve


router = APIRouter(tags=["Questions"])
log = logging.getLogger(__name__)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=400)

    @field_validator("question")
    @classmethod
    def clean(cls, text):
        text = text.strip()

        if not text:
            raise ValueError("Enter a question.")

        return text


@router.post("/api/retrieve")
def search(body: Question, response: Response):
    response.headers["Cache-Control"] = "no-store"

    try:
        return {"evidence": retrieve(body.question).hits}

    except LibraryChanged as exc:
        raise HTTPException(409, str(exc)) from exc

    except IndexBusy as exc:
        raise HTTPException(503, str(exc)) from exc

    except Exception as exc:
        log.exception("Retrieval failed")
        raise HTTPException(503, "Search is unavailable.") from exc