from pydantic import BaseModel, ConfigDict


class PolicyVersionResponse(BaseModel):
    """Version metadata available to the manager."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    policy_id: str
    version_number: int
    state: str
    original_filename: str
    storage_path: str
    file_size: int
    sha256: str
    created_at: int


class PolicyResponse(BaseModel):
    """Complete policy metadata and version information."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: str | None
    active_version_id: str | None
    created_at: int

    versions: list[PolicyVersionResponse]


class ReaderPolicyResponse(BaseModel):
    """Public metadata for an active policy version."""

    id: str
    title: str
    description: str | None
    active_version_id: str
    version_number: int