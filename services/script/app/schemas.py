"""The pydantic models of the Script service: components/schemas of the OpenAPI file.

Request models validate what clients SEND (a broken payload -> automatic 422).
Response models filter what the service ANSWERS (only the fields of the spec, right types,
optional fields omitted instead of null).
The OpenAPI file  openapi/script-openapi-v1.0.yaml  is the contract: copy it faithfully.
"""
from datetime import datetime
from enum import StrEnum
from typing import Annotated
from uuid import UUID
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

CANDIDATE_PATTERN = r"^CN[0-9]{4}$"          # synthetic candidate numbers only, e.g. CN1042
COURSE_PATTERN = r"^[A-Z]{3}[0-9]{3}$"       # e.g. CSC201


class TransferStatus(StrEnum):
    """The three statuses of a custody transfer (PROVIDED)."""

    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


# ------------------------------------------------------------------ requests (task F1, F2)
class CreateBatchSchema(BaseModel):
    """Body of POST /v1/batches: components/schemas/CreateBatchSchema."""

    # TODO M2 (task F1): declare the three fields of CreateBatchSchema from the spec:
    #   course_code        str, must match COURSE_PATTERN                -> Field(pattern=...)
    #   session_label      str, 1 to 60 characters                       -> Field(min_length=..., max_length=...)
    #   candidate_numbers  list of str, 1 to 200 items, each item matching CANDIDATE_PATTERN
    #                      -> list[Annotated[str, Field(pattern=CANDIDATE_PATTERN)]] with Field(min_length=..., max_length=...)
    # Then add a @field_validator("candidate_numbers") that raises ValueError when the list contains duplicates.
    # Docs: docs/04_script_service_guide.md, step M2.1
    course_code:str = Field(...,pattern=COURSE_PATTERN)
    session_label:str = Field(...,min_length=1,max_length=60)
    candidate_numbers: list[Annotated[str,Field(pattern=CANDIDATE_PATTERN)]] = Field(min_length=1,max_length=200)

    @field_validator("candidate_numbers")
    @classmethod
    def no_duplicate(cls,value):
        if len(value) != len(set(value)):
            raise ValueError("Duplicate candidate numbers are not allowed.")
        return value
        
    
class CreateTransferSchema(BaseModel):
    """Body of POST /v1/batches/{batch_id}/transfers: components/schemas/CreateTransferSchema."""

    # TODO M3 (task F2): one field, to_user_id, of type UUID (the person who will receive the scripts).
    to_user_id: UUID = Field(...)


# ------------------------------------------------------------------ responses (task K1)
class ScriptSchema(BaseModel):
    """One script (paper) of a batch: components/schemas/ScriptSchema."""
    id: UUID
    batch_id: UUID
    candidate_number: str


class BatchSchema(BaseModel):
    """The representation of a batch: components/schemas/BatchSchema."""
    id: UUID
    course_code: str
    session_label: str
    script_count: int
    created_by: UUID
    current_custodian_id: UUID
    created_at: datetime


class TransferSchema(BaseModel):
    """One custody transfer: components/schemas/TransferSchema."""
    id: UUID
    batch_id: UUID
    from_user_id: UUID
    to_user_id: UUID
    status: TransferStatus
    requested_at: datetime
    responded_at: datetime | None = None


class CustodianSchema(BaseModel):
    """Answer of GET /v1/batches/{batch_id}/custodian: components/schemas/CustodianSchema."""
    batch_id: UUID
    custodian_id: UUID


class BatchesSchema(BaseModel):
    """Body of GET /v1/batches: an object with the list under "batches"."""
    batches: list[BatchSchema]


class ScriptsSchema(BaseModel):
    """Body of GET /v1/batches/{batch_id}/scripts."""
    scripts: list[ScriptSchema]


class TransfersSchema(BaseModel):
    """Body of GET /v1/batches/{batch_id}/transfers."""
    transfers: list[TransferSchema]
