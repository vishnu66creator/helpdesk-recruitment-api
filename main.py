"""
Helpdesk + Recruitment Skills — Combined Backend API
=====================================================
Modules merged:
  • OCA/helpdesk → helpdesk_product   (product on tickets)
  • odoo/addons  → hr_recruitment_skills  (skills on applicants → employees)

Run:
    uvicorn main:app --reload

Docs:
    http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.database import init_db
from app.routers.api import router

app = FastAPI(
    title="Helpdesk + Recruitment Skills API",
    description="""
## Combined Backend API

Merges two Odoo modules into one standalone FastAPI service:

| Source Module | What it contributes |
|---|---|
| `OCA/helpdesk → helpdesk_product` | Products linked to helpdesk tickets |
| `odoo/addons → hr_recruitment_skills` | Skills on applicants, transferred to employees on hire |

### Combined Logic (unique to this API)
- **Products carry required skills** — defines what support skills are needed per product
- **Applicant match score** — auto-calculated against product's required skills via job position
- **Smart agent suggestion** — given a ticket, rank employees by skill match to its product
""",
    version="1.0.0",
)

# Enable CORS to allow cross-origin requests from any frontend application
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

app.include_router(router, prefix="/api/v1")

@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "api": "Helpdesk + Recruitment Skills Combined API v1.0"}
