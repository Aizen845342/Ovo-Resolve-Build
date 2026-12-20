from pydantic import BaseModel, AwareDatetime, Field, ValidationError
from typing import Literal

class Msg(BaseModel):
    content: str
    timestamp: AwareDatetime
    msg_id: str
    sender_id: str
    sender_role: Literal["brand", "creator", "manager"]
    audience: Literal["shared", "internal"]
class manage_deal(BaseModel):
    production_hours: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    revision_hours: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    review_hours: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    allow_disclosure_choice: bool = False
    allow_schedule: bool = False
class Deal(BaseModel):
    deal_id: str
    brand_name: str
    creator_name: str
    messages: list[Msg]
    currenttime: AwareDatetime
    policy: manage_deal
    launch_deadline: AwareDatetime | None = None
class Event(BaseModel):
    event_type: Literal[
    "approval_pending",
    "approval_granted",
    "choice_requested",
    "choice_authorized",
    "choice_confirmed",
    "launch_deadline",
    "review_hours",
    "delivery_eta",
    "contact_hold",
    "deal_cancelled"
]
    value: str|float|None
    msg_id: str
    quote: str
class Decision(BaseModel):
    action: Literal[
        "wait",
        "proceed",
        "cancel",
        "review",
        "ask_creator",
        "respond",
        "clarify",
        "renegotiate",
        "pause"
    ]
    reason: str
    draft: str | None = None
class Deal_state(BaseModel):
    deal_id: str
    approval_state: Literal[
        "no_approval",
        "approval_pending",
        "approval_granted"
    ] = "no_approval"
    cancelled: bool = False
    contact_hold: bool = False
    evidence: list[Event] = Field(default_factory=list)
    choice_state: Literal[
        "not_requested",
        "requested",
        "authorized",
        "confirmed"
    ] = "not_requested"
    choice_value: str | None = None
    can_share_choice: bool = False
    schedule: Schedule | None = None
class Results(BaseModel):
    deal_id: str
    decision: Decision
    state: Deal_state|None = None
class Schedule(BaseModel):
    status: Literal["feasible", "at_risk", "unknown"]
    available_hours: float
    required_hours: float | None = None
    slack_hours: float | None = None