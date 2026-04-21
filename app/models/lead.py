"""
lead.py — Pydantic data models for leads and call outcomes.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class LeadSource(str, Enum):
    """Source channel the lead came from."""

    OFFLINE = "offline"
    NAT_UNPAID = "nat_unpaid"
    COLLEGE_DOST = "college_dost"
    OTHER = "other"


class LeadStatus(str, Enum):
    """Current status of the lead in the pipeline."""

    PENDING = "PENDING"
    INTERESTED = "INTERESTED"
    NOT_INTERESTED = "NOT_INTERESTED"
    CALLBACK = "CALLBACK"
    REGISTERED = "REGISTERED"
    EXHAUSTED = "EXHAUSTED"


class Lead(BaseModel):
    """Represents a single outbound lead."""

    id: str = Field(..., example="L001")
    name: str = Field(..., example="Arjun Sharma")
    phone: str = Field(..., example="+919876543210")
    source: LeadSource = LeadSource.OFFLINE
    status: LeadStatus = LeadStatus.PENDING
    attempt_count: int = 0
    notes: Optional[str] = None


class CallOutcome(BaseModel):
    """Result of a completed call session."""

    lead_id: str
    phone: str
    outcome: str
    drop_off_stage: Optional[str]
    transcript: list
