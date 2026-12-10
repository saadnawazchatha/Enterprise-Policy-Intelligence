from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
)

from app.auth.routes import require_manager

from app.policies.schemas import (
    PolicyResponse,
    ReaderPolicyResponse,
)

from app.policies.service import (
    get_policy,
    list_policies,
    list_reader_policies,
)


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