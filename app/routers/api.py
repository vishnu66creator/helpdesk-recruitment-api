"""
Routers – all endpoints for the combined API (MongoDB version)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from app.models.database import (
    db, TicketState as DBTicketState, SkillLevel as DBSkillLevel
)
from app.schemas.schemas import (
    SkillTypeCreate, SkillTypeOut,
    SkillCreate, SkillOut,
    ProductCreate, ProductOut, ProductSkillCreate, ProductSkillOut,
    TicketCreate, TicketUpdate, TicketOut,
    ApplicantCreate, ApplicantOut, ApplicantStageUpdate,
    EmployeeOut, SkillMatchResult,
    JobPositionCreate, JobPositionOut
)

# ── DB Session dependency ─────────────────────────────────────────────────────

def get_db():
    """Yield the PyMongo database instance."""
    yield db


router = APIRouter()


# ── MongoDB serialization & population helpers ──────────────────────────────

def serialize_doc(doc):
    """Recursively convert MongoDB ObjectId instances to strings."""
    if not doc:
        return None
    doc = dict(doc)
    if "_id" in doc:
        doc["id"] = str(doc["_id"])
        del doc["_id"]
    for k, v in doc.items():
        if isinstance(v, list):
            doc[k] = [serialize_doc(item) if isinstance(item, dict) else item for item in v]
        elif isinstance(v, dict):
            doc[k] = serialize_doc(v)
        elif isinstance(v, ObjectId):
            doc[k] = str(v)
    return doc


def populate_product_skills(product, database):
    """Join and embed actual skill docs inside product required_skills."""
    product_copy = dict(product)
    populated_skills = []
    for req in product_copy.get("required_skills", []):
        skill_doc = database.skills.find_one({"_id": ObjectId(req["skill_id"])})
        if skill_doc:
            req_copy = dict(req)
            req_copy["id"] = str(req.get("_id", req["skill_id"]))
            req_copy["skill"] = serialize_doc(skill_doc)
            populated_skills.append(req_copy)
    product_copy["required_skills"] = populated_skills
    return product_copy


def populate_applicant_skills(applicant, database):
    """Join and embed actual skill docs inside applicant skills."""
    applicant_copy = dict(applicant)
    populated_skills = []
    for s in applicant_copy.get("skills", []):
        skill_doc = database.skills.find_one({"_id": ObjectId(s["skill_id"])})
        if skill_doc:
            s_copy = dict(s)
            s_copy["id"] = str(s.get("_id", s["skill_id"]))
            s_copy["skill"] = serialize_doc(skill_doc)
            populated_skills.append(s_copy)
    applicant_copy["skills"] = populated_skills
    return applicant_copy


def populate_employee_skills(employee, database):
    """Join and embed actual skill docs inside employee skills."""
    employee_copy = dict(employee)
    populated_skills = []
    for s in employee_copy.get("skills", []):
        skill_doc = database.skills.find_one({"_id": ObjectId(s["skill_id"])})
        if skill_doc:
            s_copy = dict(s)
            s_copy["id"] = str(s.get("_id", s["skill_id"]))
            s_copy["skill"] = serialize_doc(skill_doc)
            populated_skills.append(s_copy)
    employee_copy["skills"] = populated_skills
    return employee_copy


# ═══════════════════════════════════════════════════════════════
# SKILL TYPES
# ═══════════════════════════════════════════════════════════════

@router.post("/skill-types", response_model=SkillTypeOut, status_code=201, tags=["Skills"])
def create_skill_type(payload: SkillTypeCreate, database = Depends(get_db)):
    """Create a skill category (e.g. 'Programming', 'Communication')."""
    doc = payload.model_dump()
    doc["created_at"] = datetime.utcnow()
    try:
        res = database.skill_types.insert_one(doc)
    except Exception as e:
        raise HTTPException(400, f"Skill type already exists: {e}")
    doc["_id"] = res.inserted_id
    return serialize_doc(doc)


@router.get("/skill-types", response_model=List[SkillTypeOut], tags=["Skills"])
def list_skill_types(database = Depends(get_db)):
    docs = list(database.skill_types.find())
    return [serialize_doc(doc) for doc in docs]


# ═══════════════════════════════════════════════════════════════
# SKILLS
# ═══════════════════════════════════════════════════════════════

@router.post("/skills", response_model=SkillOut, status_code=201, tags=["Skills"])
def create_skill(payload: SkillCreate, database = Depends(get_db)):
    """Create a skill (e.g. 'Python', 'Networking')."""
    if not ObjectId.is_valid(payload.skill_type_id):
        raise HTTPException(400, "Invalid skill_type_id format")
    
    st = database.skill_types.find_one({"_id": ObjectId(payload.skill_type_id)})
    if not st:
        raise HTTPException(404, "Skill type not found")
        
    doc = payload.model_dump()
    doc["created_at"] = datetime.utcnow()
    try:
        res = database.skills.insert_one(doc)
    except Exception as e:
        raise HTTPException(400, f"Skill already exists: {e}")
    doc["_id"] = res.inserted_id
    return serialize_doc(doc)


@router.get("/skills", response_model=List[SkillOut], tags=["Skills"])
def list_skills(skill_type_id: Optional[str] = None, database = Depends(get_db)):
    q = {}
    if skill_type_id:
        if not ObjectId.is_valid(skill_type_id):
            raise HTTPException(400, "Invalid skill_type_id format")
        q["skill_type_id"] = skill_type_id
    docs = list(database.skills.find(q))
    return [serialize_doc(doc) for doc in docs]


# ═══════════════════════════════════════════════════════════════
# PRODUCTS  (helpdesk_product core)
# ═══════════════════════════════════════════════════════════════

@router.post("/products", response_model=ProductOut, status_code=201, tags=["Products"])
def create_product(payload: ProductCreate, database = Depends(get_db)):
    """Create a product that can be linked to helpdesk tickets."""
    doc = payload.model_dump()
    doc["active"] = True
    doc["created_at"] = datetime.utcnow()
    doc["required_skills"] = []
    try:
        res = database.products.insert_one(doc)
    except Exception as e:
        raise HTTPException(400, f"Product reference already exists: {e}")
    doc["_id"] = res.inserted_id
    return serialize_doc(doc)


@router.get("/products", response_model=List[ProductOut], tags=["Products"])
def list_products(database = Depends(get_db)):
    docs = list(database.products.find({"active": True}))
    res = []
    for doc in docs:
        populated = populate_product_skills(doc, database)
        res.append(serialize_doc(populated))
    return res


@router.get("/products/{product_id}", response_model=ProductOut, tags=["Products"])
def get_product(product_id: str, database = Depends(get_db)):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(400, "Invalid product_id format")
    p = database.products.find_one({"_id": ObjectId(product_id)})
    if not p:
        raise HTTPException(404, "Product not found")
    populated = populate_product_skills(p, database)
    return serialize_doc(populated)


@router.post("/products/{product_id}/required-skills",
             response_model=ProductSkillOut, status_code=201, tags=["Products"])
def add_required_skill(product_id: str, payload: ProductSkillCreate,
                        database = Depends(get_db)):
    """
    [Combined logic] Attach a required skill (with min level) to a product.
    This tells the recruitment system what skills a support agent needs
    to handle tickets for this product.
    """
    if not ObjectId.is_valid(product_id):
        raise HTTPException(400, "Invalid product_id format")
    product = database.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(404, "Product not found")
        
    if not ObjectId.is_valid(payload.skill_id):
        raise HTTPException(400, "Invalid skill_id format")
    skill = database.skills.find_one({"_id": ObjectId(payload.skill_id)})
    if not skill:
        raise HTTPException(404, "Skill not found")

    sub_id = ObjectId()
    sub_doc = {
        "_id": sub_id,
        "skill_id": payload.skill_id,
        "min_level": payload.min_level,
        "is_mandatory": payload.is_mandatory
    }
    
    database.products.update_one(
        {"_id": ObjectId(product_id)},
        {"$push": {"required_skills": sub_doc}}
    )
    
    result = {
        "id": str(sub_id),
        "skill_id": payload.skill_id,
        "min_level": payload.min_level,
        "is_mandatory": payload.is_mandatory,
        "skill": serialize_doc(skill)
    }
    return result


@router.get("/products/{product_id}/required-skills",
            response_model=List[ProductSkillOut], tags=["Products"])
def get_required_skills(product_id: str, database = Depends(get_db)):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(400, "Invalid product_id format")
    product = database.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(404, "Product not found")
        
    res = []
    for req in product.get("required_skills", []):
        skill_doc = database.skills.find_one({"_id": ObjectId(req["skill_id"])})
        res.append({
            "id": str(req.get("_id", req["skill_id"])),
            "skill_id": req["skill_id"],
            "min_level": req["min_level"],
            "is_mandatory": req["is_mandatory"],
            "skill": serialize_doc(skill_doc)
        })
    return res


# ═══════════════════════════════════════════════════════════════
# HELPDESK TICKETS  (helpdesk_product core)
# ═══════════════════════════════════════════════════════════════

@router.post("/tickets", response_model=TicketOut, status_code=201, tags=["Helpdesk"])
def create_ticket(payload: TicketCreate, database = Depends(get_db)):
    """
    Create a helpdesk ticket, optionally linked to a product.
    """
    if payload.product_id:
        if not ObjectId.is_valid(payload.product_id):
            raise HTTPException(400, "Invalid product_id format")
        p = database.products.find_one({"_id": ObjectId(payload.product_id)})
        if not p:
            raise HTTPException(404, "Product not found")

    doc = payload.model_dump()
    doc["state"] = DBTicketState.new
    doc["created_at"] = datetime.utcnow()
    doc["closed_at"] = None
    doc["assigned_employee_id"] = None
    
    res = database.helpdesk_tickets.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_doc(doc)


@router.get("/tickets", response_model=List[TicketOut], tags=["Helpdesk"])
def list_tickets(product_id: Optional[str] = None,
                 state: Optional[str] = None,
                 database = Depends(get_db)):
    q = {}
    if product_id:
        if not ObjectId.is_valid(product_id):
            raise HTTPException(400, "Invalid product_id format")
        q["product_id"] = product_id
    if state:
        q["state"] = state
    docs = list(database.helpdesk_tickets.find(q))
    return [serialize_doc(doc) for doc in docs]


@router.get("/tickets/{ticket_id}", response_model=TicketOut, tags=["Helpdesk"])
def get_ticket(ticket_id: str, database = Depends(get_db)):
    if not ObjectId.is_valid(ticket_id):
        raise HTTPException(400, "Invalid ticket_id format")
    t = database.helpdesk_tickets.find_one({"_id": ObjectId(ticket_id)})
    if not t:
        raise HTTPException(404, "Ticket not found")
    return serialize_doc(t)


@router.patch("/tickets/{ticket_id}", response_model=TicketOut, tags=["Helpdesk"])
def update_ticket(ticket_id: str, payload: TicketUpdate, database = Depends(get_db)):
    """Update ticket state or assigned employee."""
    if not ObjectId.is_valid(ticket_id):
        raise HTTPException(400, "Invalid ticket_id format")
    t = database.helpdesk_tickets.find_one({"_id": ObjectId(ticket_id)})
    if not t:
        raise HTTPException(404, "Ticket not found")

    data = payload.model_dump(exclude_unset=True)

    # Auto-set closed_at when resolved/closed
    if "state" in data and data["state"] in ("resolved", "closed"):
        data["closed_at"] = datetime.utcnow()

    if "assigned_employee_id" in data and data["assigned_employee_id"]:
        if not ObjectId.is_valid(data["assigned_employee_id"]):
            raise HTTPException(400, "Invalid assigned_employee_id format")
        emp = database.employees.find_one({"_id": ObjectId(data["assigned_employee_id"])})
        if not emp:
            raise HTTPException(404, "Employee not found")

    database.helpdesk_tickets.update_one({"_id": ObjectId(ticket_id)}, {"$set": data})
    updated_t = database.helpdesk_tickets.find_one({"_id": ObjectId(ticket_id)})
    return serialize_doc(updated_t)


# ═══════════════════════════════════════════════════════════════
# JOB POSITIONS
# ═══════════════════════════════════════════════════════════════

@router.post("/job-positions", response_model=JobPositionOut, status_code=201, tags=["Recruitment"])
def create_job_position(payload: JobPositionCreate, database = Depends(get_db)):
    """
    [Combined logic] Create a job position. Link it to a product to
    auto-inherit that product's required skills as desired candidate skills.
    """
    if payload.product_id:
        if not ObjectId.is_valid(payload.product_id):
            raise HTTPException(400, "Invalid product_id format")
        p = database.products.find_one({"_id": ObjectId(payload.product_id)})
        if not p:
            raise HTTPException(404, "Product not found")
            
    doc = payload.model_dump()
    doc["created_at"] = datetime.utcnow()
    
    res = database.job_positions.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_doc(doc)


@router.get("/job-positions", response_model=List[JobPositionOut], tags=["Recruitment"])
def list_job_positions(database = Depends(get_db)):
    docs = list(database.job_positions.find())
    return [serialize_doc(doc) for doc in docs]


# ═══════════════════════════════════════════════════════════════
# APPLICANTS  (hr_recruitment_skills core)
# ═══════════════════════════════════════════════════════════════

LEVEL_RANK = {
    DBSkillLevel.beginner: 1,
    DBSkillLevel.intermediate: 2,
    DBSkillLevel.advanced: 3,
    DBSkillLevel.expert: 4,
}

def _compute_match_score(skills_list, job_position_id: Optional[str], database) -> float:
    """
    [Combined logic] Calculate how well an applicant's skills match the
    skills required by the product linked to their job position.
    Returns a 0-100 score.
    """
    if not job_position_id:
        return 0.0
    if not ObjectId.is_valid(job_position_id):
        return 0.0

    jp = database.job_positions.find_one({"_id": ObjectId(job_position_id)})
    if not jp or not jp.get("product_id"):
        return 0.0

    product = database.products.find_one({"_id": ObjectId(jp["product_id"])})
    if not product:
        return 0.0

    required = [req for req in product.get("required_skills", []) if req.get("is_mandatory", True)]
    if not required:
        return 100.0  # no requirements = full match

    applicant_skill_map = {s["skill_id"]: s["level"] for s in skills_list}
    matched = 0

    for req in required:
        candidate_level = applicant_skill_map.get(req["skill_id"])
        if candidate_level and LEVEL_RANK.get(candidate_level, 0) >= LEVEL_RANK.get(req["min_level"], 0):
            matched += 1

    return round((matched / len(required)) * 100, 2)


@router.post("/applicants", response_model=ApplicantOut, status_code=201, tags=["Recruitment"])
def create_applicant(payload: ApplicantCreate, database = Depends(get_db)):
    """
    Submit a job application with a list of skills.
    Match score is auto-calculated against the product's required skills.
    """
    if payload.job_position_id:
        if not ObjectId.is_valid(payload.job_position_id):
            raise HTTPException(400, "Invalid job_position_id format")
        jp = database.job_positions.find_one({"_id": ObjectId(payload.job_position_id)})
        if not jp:
            raise HTTPException(404, "Job position not found")

    data = payload.model_dump()
    skills_data = data.pop("skills", [])

    skills_list = []
    for s in skills_data:
        if not ObjectId.is_valid(s["skill_id"]):
            raise HTTPException(400, f"Invalid skill_id format: {s['skill_id']}")
        
        skill = database.skills.find_one({"_id": ObjectId(s["skill_id"])})
        if not skill:
            raise HTTPException(404, f"Skill not found with ID: {s['skill_id']}")
            
        skills_list.append({
            "_id": ObjectId(),
            "skill_id": s["skill_id"],
            "level": s["level"]
        })

    data["skills"] = skills_list
    data["stage"] = "new"
    data["created_at"] = datetime.utcnow()
    data["match_score"] = _compute_match_score(skills_list, data.get("job_position_id"), database)

    res = database.applicants.insert_one(data)
    data["_id"] = res.inserted_id
    
    populated = populate_applicant_skills(data, database)
    return serialize_doc(populated)


@router.get("/applicants", response_model=List[ApplicantOut], tags=["Recruitment"])
def list_applicants(job_position_id: Optional[str] = None,
                    stage: Optional[str] = None,
                    database = Depends(get_db)):
    q = {}
    if job_position_id:
        if not ObjectId.is_valid(job_position_id):
            raise HTTPException(400, "Invalid job_position_id format")
        q["job_position_id"] = job_position_id
    if stage:
        q["stage"] = stage
        
    docs = list(database.applicants.find(q).sort("match_score", -1))
    res = []
    for doc in docs:
        populated = populate_applicant_skills(doc, database)
        res.append(serialize_doc(populated))
    return res


@router.patch("/applicants/{applicant_id}/stage",
              response_model=ApplicantOut, tags=["Recruitment"])
def update_applicant_stage(applicant_id: str, payload: ApplicantStageUpdate,
                            database = Depends(get_db)):
    """Advance an applicant through recruitment stages."""
    if not ObjectId.is_valid(applicant_id):
        raise HTTPException(400, "Invalid applicant_id format")
    app = database.applicants.find_one({"_id": ObjectId(applicant_id)})
    if not app:
        raise HTTPException(404, "Applicant not found")
        
    database.applicants.update_one(
        {"_id": ObjectId(applicant_id)},
        {"$set": {"stage": payload.stage}}
    )
    
    updated_app = database.applicants.find_one({"_id": ObjectId(applicant_id)})
    populated = populate_applicant_skills(updated_app, database)
    return serialize_doc(populated)


# ═══════════════════════════════════════════════════════════════
# HIRE  — transfers skills applicant → employee
# ═══════════════════════════════════════════════════════════════

@router.post("/applicants/{applicant_id}/hire",
             response_model=EmployeeOut, status_code=201, tags=["Recruitment"])
def hire_applicant(applicant_id: str, database = Depends(get_db)):
    """
    [hr_recruitment_skills core action]
    Hire the applicant:
      1. Set stage → 'hired'
      2. Create an Employee record
      3. Copy all ApplicantSkill → EmployeeSkill  (skill transfer logic)
    """
    if not ObjectId.is_valid(applicant_id):
        raise HTTPException(400, "Invalid applicant_id format")
    app = database.applicants.find_one({"_id": ObjectId(applicant_id)})

    if not app:
        raise HTTPException(404, "Applicant not found")
    if app.get("stage") == "refused":
        raise HTTPException(400, "Cannot hire a refused applicant")
        
    # Check if already hired
    existing_emp = database.employees.find_one({"applicant_id": str(applicant_id)})
    if existing_emp:
        raise HTTPException(400, "Applicant is already hired")

    emp_skills = []
    for a_skill in app.get("skills", []):
        emp_skills.append({
            "_id": ObjectId(),
            "skill_id": a_skill["skill_id"],
            "level": a_skill["level"]
        })

    emp_doc = {
        "name": app["name"],
        "email": app.get("email"),
        "applicant_id": str(applicant_id),
        "created_at": datetime.utcnow(),
        "skills": emp_skills
    }
    
    res = database.employees.insert_one(emp_doc)
    emp_doc["_id"] = res.inserted_id

    database.applicants.update_one(
        {"_id": ObjectId(applicant_id)},
        {"$set": {"stage": "hired"}}
    )
    
    populated = populate_employee_skills(emp_doc, database)
    return serialize_doc(populated)


# ═══════════════════════════════════════════════════════════════
# EMPLOYEES
# ═══════════════════════════════════════════════════════════════

@router.get("/employees", response_model=List[EmployeeOut], tags=["Employees"])
def list_employees(database = Depends(get_db)):
    docs = list(database.employees.find())
    res = []
    for doc in docs:
        populated = populate_employee_skills(doc, database)
        res.append(serialize_doc(populated))
    return res


@router.get("/employees/{employee_id}", response_model=EmployeeOut, tags=["Employees"])
def get_employee(employee_id: str, database = Depends(get_db)):
    if not ObjectId.is_valid(employee_id):
        raise HTTPException(400, "Invalid employee_id format")
    emp = database.employees.find_one({"_id": ObjectId(employee_id)})
    if not emp:
        raise HTTPException(404, "Employee not found")
    populated = populate_employee_skills(emp, database)
    return serialize_doc(populated)


# ═══════════════════════════════════════════════════════════════
# SMART ASSIGNMENT  (combined unique logic)
# ═══════════════════════════════════════════════════════════════

@router.get("/tickets/{ticket_id}/suggest-agents",
            response_model=List[SkillMatchResult], tags=["Smart Assignment"])
def suggest_agents(ticket_id: str, database = Depends(get_db)):
    """
    [Combined logic — unique to this API]
    Given a ticket linked to a product, rank all employees by how well
    their skills match the product's required skills.
    Returns a ranked list with match %, matched skills, and missing skills.
    """
    if not ObjectId.is_valid(ticket_id):
        raise HTTPException(400, "Invalid ticket_id format")
    ticket = database.helpdesk_tickets.find_one({"_id": ObjectId(ticket_id)})
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    if not ticket.get("product_id"):
        raise HTTPException(400, "Ticket has no product attached; cannot suggest agents")

    product = database.products.find_one({"_id": ObjectId(ticket["product_id"])})
    if not product:
        raise HTTPException(404, "Product not found")

    required = product.get("required_skills", [])
    employees = list(database.employees.find())

    results: List[SkillMatchResult] = []

    for emp in employees:
        emp_skill_map = {es["skill_id"]: es["level"] for es in emp.get("skills", [])}
        matched, missing = [], []

        for req in required:
            skill_doc = database.skills.find_one({"_id": ObjectId(req["skill_id"])})
            skill_name = skill_doc["name"] if skill_doc else "Unknown Skill"
            
            emp_level = emp_skill_map.get(req["skill_id"])
            if emp_level and LEVEL_RANK.get(emp_level, 0) >= LEVEL_RANK.get(req["min_level"], 0):
                matched.append(skill_name)
            else:
                missing.append(skill_name)

        score = (len(matched) / len(required) * 100) if required else 100.0
        results.append(SkillMatchResult(
            employee_id=str(emp["_id"]),
            employee_name=emp["name"],
            match_score=round(score, 2),
            matched_skills=matched,
            missing_skills=missing,
        ))

    return sorted(results, key=lambda x: x.match_score, reverse=True)
