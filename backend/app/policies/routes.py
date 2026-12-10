from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
)

from python_multipart.exceptions import MultipartParseError

from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from app.config import MAX_UPLOAD_REQUEST_BYTES

from app.auth.routes import (
    require_manager,
    verify_request_origin,
)

from app.policies.schemas import (
    PolicyResponse,
    ReaderPolicyResponse,
    PolicyUploadResponse,
    ProcessingJobResponse,
)

from app.policies.service import (
    get_policy,
    list_policies,
    list_reader_policies,
)

from app.policies.uploads import (
    submit_policy_upload,
    get_processing_job,
)

from app.policies.validation import UploadValidationError


# Protected routes available only to the manager.
management_policy_router = APIRouter(
    prefix="/api/management/policies",
    tags=["Policy Management"],
    dependencies=[Depends(require_manager)],
)


# Public routes for internal readers.
reader_policy_router = APIRouter(
    prefix="/api/policies",
    tags=["Policy Library"],
)


@management_policy_router.get(
    "",
    response_model=list[PolicyResponse],
)
def get_management_policies(response: Response):
    """Retrieve the complete policy catalog."""

    response.headers["Cache-Control"] = "no-store"

    return list_policies()


@management_policy_router.post(
    "",
    response_model=PolicyUploadResponse,
    status_code=202,
    dependencies=[Depends(verify_request_origin)],
    openapi_extra={
        "parameters": [
            {
                "name": "X-Policy-Request",
                "in": "header",
                "required": True,
                "schema": {
                    "type": "string",
                    "enum": ["1"],
                },
            }
        ],
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["title", "file"],
                        "properties": {
                            "title": {
                                "type": "string",
                                "maxLength": 255,
                            },
                            "description": {
                                "type": "string",
                                "maxLength": 5000,
                            },
                            "file": {
                                "type": "string",
                                "format": "binary",
                            },
                        },
                    }
                }
            },
        },
    },
)
async def upload_policy(
    request: Request,
    response: Response,
):
    """Validate and queue a new policy document."""

    # Only accept multipart requests containing a file.
    content_type = (
        request.headers.get("content-type", "")
        .split(";", 1)[0]
        .strip()
        .lower()
    )

    if content_type != "multipart/form-data":
        raise HTTPException(
            status_code=415,
            detail="Expected multipart/form-data.",
        )

    # Require a bounded request body before parsing.
    if request.headers.get("transfer-encoding"):
        raise HTTPException(
            status_code=411,
            detail="Uploads require a known content length.",
        )

    content_length = request.headers.get("content-length")

    if content_length is None:
        raise HTTPException(
            status_code=411,
            detail="Upload content length is required.",
        )

    try:
        request_size = int(content_length)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid content length.",
        )

    if request_size <= 0:
        raise HTTPException(
            status_code=400,
            detail="Upload request is empty.",
        )

    if request_size > MAX_UPLOAD_REQUEST_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Upload request exceeds the permitted size.",
        )

    try:
        # Parse one file and at most two metadata fields.
        async with request.form(
            max_files=1,
            max_fields=2,
            max_part_size=24 * 1024,
        ) as form:

            title = form.get("title")
            description = form.get("description")
            document = form.get("file")

            allowed_fields = {
                "title",
                "description",
                "file",
            }

            if not set(form.keys()).issubset(allowed_fields):
                raise HTTPException(
                    status_code=422,
                    detail="Unexpected upload form fields.",
                )

            if (
                len(form.getlist("title")) != 1
                or len(form.getlist("file")) != 1
                or len(form.getlist("description")) > 1
            ):
                raise HTTPException(
                    status_code=422,
                    detail="Invalid or repeated upload fields.",
                )

            if not isinstance(title, str):
                raise HTTPException(
                    status_code=422,
                    detail="A policy title is required.",
                )

            if (
                description is not None
                and not isinstance(description, str)
            ):
                raise HTTPException(
                    status_code=422,
                    detail="Invalid policy description.",
                )

            if not isinstance(document, UploadFile):
                raise HTTPException(
                    status_code=422,
                    detail="A policy document is required.",
                )

            # Run blocking validation and storage outside
            # the asynchronous event loop.
            result = await run_in_threadpool(
                submit_policy_upload,
                title=title,
                description=description,
                filename=document.filename or "",
                source=document.file,
            )

    except UploadValidationError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail=str(error),
        ) from error

    except MultipartParseError as error:
        raise HTTPException(
            status_code=400,
            detail="Malformed multipart upload.",
        ) from error

    # A duplicate returns the original processing job.
    response.status_code = 200 if result.duplicate else 202

    response.headers["Cache-Control"] = "no-store"

    response.headers["Location"] = (
        f"/api/management/policies/jobs/{result.job.id}"
    )

    return result


@management_policy_router.get(
    "/jobs/{job_id}",
    response_model=ProcessingJobResponse,
)
def get_job_status(
    job_id: str,
    response: Response,
):
    """Retrieve the status of a processing job."""

    response.headers["Cache-Control"] = "no-store"

    job = get_processing_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Processing job not found.",
        )

    return job


@management_policy_router.get(
    "/{policy_id}",
    response_model=PolicyResponse,
)
def get_management_policy(
    policy_id: str,
    response: Response,
):
    """Retrieve an individual policy and its versions."""

    response.headers["Cache-Control"] = "no-store"

    policy = get_policy(policy_id)

    if policy is None:
        raise HTTPException(
            status_code=404,
            detail="Policy not found.",
        )

    return policy


@reader_policy_router.get(
    "",
    response_model=list[ReaderPolicyResponse],
)
def get_public_policies(response: Response):
    """Retrieve only published and active policies."""

    response.headers["Cache-Control"] = "no-store"

    return list_reader_policies()