from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TicketState(str, Enum):
    new        = "new"
    in_progress = "in_progress"
    waiting    = "waiting"
    resolved   = "resolved"
    closed     = "closed"

class ApplicantStage(str, Enum):
    new               = "new"
    qualification     = "qualification"
    first_interview   = "first_interview"
    second_interview  = "second_interview"
    contract_proposed = "contract_proposed"
    hired             = "hired"
    refused           = "refused"

class SkillLevel(str, Enum):
    beginner     = "beginner"
    intermediate = "intermediate"
    advanced     = "advanced"
    expert       = "expert"


# ── Skill Type ──────────────────────────────
class SkillTypeCreate(BaseModel):
    name: str
    description: Optional[str] = None

class SkillTypeOut(SkillTypeCreate):
    id: str
    created_at: datetime
    class Config: 
        from_attributes = True


# ── Skill ────────────────────────────────────
class SkillCreate(BaseModel):
    name: str
    skill_type_id: str

class SkillOut(SkillCreate):
    id: str
    created_at: datetime
    class Config: 
        from_attributes = True


# ── Product Required Skill ───────────────────
class ProductSkillCreate(BaseModel):
    skill_id: str
    min_level: SkillLevel = SkillLevel.intermediate
    is_mandatory: bool = True

class ProductSkillOut(ProductSkillCreate):
    id: str
    skill: SkillOut
    class Config: 
        from_attributes = True


# ── Product ──────────────────────────────────
class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    reference: Optional[str] = None

class ProductOut(ProductCreate):
    id: str
    active: bool
    created_at: datetime
    required_skills: List[ProductSkillOut] = []
    class Config: 
        from_attributes = True


# ── Helpdesk Ticket ──────────────────────────
class TicketCreate(BaseModel):
    name: str
    description: Optional[str] = None
    priority: int = Field(default=1, ge=1, le=3)
    product_id: Optional[str] = None
    partner_name: Optional[str] = None
    partner_email: Optional[str] = None

class TicketUpdate(BaseModel):
    state: Optional[TicketState] = None
    assigned_employee_id: Optional[str] = None
    description: Optional[str] = None

class TicketOut(TicketCreate):
    id: str
    state: TicketState
    assigned_employee_id: Optional[str] = None
    created_at: datetime
    closed_at: Optional[datetime] = None
    class Config: 
        from_attributes = True


# ── Applicant Skill ──────────────────────────
class ApplicantSkillCreate(BaseModel):
    skill_id: str
    level: SkillLevel

class ApplicantSkillOut(ApplicantSkillCreate):
    id: str
    skill: SkillOut
    class Config: 
        from_attributes = True


# ── Applicant ────────────────────────────────
class ApplicantCreate(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    job_position_id: Optional[str] = None
    skills: List[ApplicantSkillCreate] = []

class ApplicantStageUpdate(BaseModel):
    stage: ApplicantStage

class ApplicantOut(BaseModel):
    id: str
    name: str
    email: Optional[str]
    phone: Optional[str]
    stage: ApplicantStage
    job_position_id: Optional[str] = None
    match_score: float
    created_at: datetime
    skills: List[ApplicantSkillOut] = []
    class Config: 
        from_attributes = True


# ── Employee Skill ────────────────────────────
class EmployeeSkillOut(BaseModel):
    id: str
    skill_id: str
    level: SkillLevel
    skill: SkillOut
    class Config: 
        from_attributes = True


# ── Employee ──────────────────────────────────
class EmployeeOut(BaseModel):
    id: str
    name: str
    email: Optional[str]
    applicant_id: Optional[str] = None
    created_at: datetime
    skills: List[EmployeeSkillOut] = []
    class Config: 
        from_attributes = True


# ── Skill Match Response ─────────────────────
class SkillMatchResult(BaseModel):
    employee_id: str
    employee_name: str
    match_score: float           # 0-100 %
    matched_skills: List[str]
    missing_skills: List[str]


# ── Job Position ──────────────────────────────
class JobPositionCreate(BaseModel):
    title: str
    product_id: Optional[str] = None

class JobPositionOut(JobPositionCreate):
    id: str
    created_at: datetime
    class Config: 
        from_attributes = True
