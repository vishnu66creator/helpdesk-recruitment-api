"""
Combined Database Models & Connections — MongoDB
==============================================
Replaces SQLite/SQLAlchemy with PyMongo.
"""

from pymongo import MongoClient, ASCENDING
import enum
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://karupu98765_db_user:IZUg89GkAbDKl43O@cluster0.42w3nwh.mongodb.net/?appName=Cluster0")
DB_NAME = os.getenv("MONGO_DB_NAME", "helpdesk_recruitment")

# Create a global MongoClient instance
client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# ─────────────────────────────────────────────
# ENUMS
# ─────────────────────────────────────────────

class TicketState(str, enum.Enum):
    new       = "new"
    in_progress = "in_progress"
    waiting   = "waiting"
    resolved  = "resolved"
    closed    = "closed"

class ApplicantStage(str, enum.Enum):
    new          = "new"
    qualification = "qualification"
    first_interview = "first_interview"
    second_interview = "second_interview"
    contract_proposed = "contract_proposed"
    hired        = "hired"
    refused      = "refused"

class SkillLevel(str, enum.Enum):
    beginner     = "beginner"
    intermediate = "intermediate"
    advanced     = "advanced"
    expert       = "expert"


# ─────────────────────────────────────────────
# SCHEMA DOCUMENTATION FOR REFERENCE
# ─────────────────────────────────────────────
"""
Document structure examples in MongoDB:

1. skill_types collection:
   {
       "_id": ObjectId("..."),
       "name": "Programming",
       "description": "Coding and scripting skills",
       "created_at": datetime
   }

2. skills collection:
   {
       "_id": ObjectId("..."),
       "name": "Python",
       "skill_type_id": ObjectId("..."),
       "created_at": datetime
   }

3. products collection:
   {
       "_id": ObjectId("..."),
       "name": "Cloud CRM",
       "description": "Enterprise customer management system",
       "reference": "CRM-001",
       "active": true,
       "created_at": datetime,
       "required_skills": [
           {
               "skill_id": ObjectId("..."),
               "min_level": "intermediate",
               "is_mandatory": true
           }
       ]
   }

4. job_positions collection:
   {
       "_id": ObjectId("..."),
       "title": "Senior Python Engineer",
       "product_id": ObjectId("..."),
       "created_at": datetime
   }

5. applicants collection:
   {
       "_id": ObjectId("..."),
       "name": "Alice Johnson",
       "email": "alice@example.com",
       "phone": "555-1234",
       "stage": "new",
       "job_position_id": ObjectId("..."),
       "match_score": 0.0,
       "created_at": datetime,
       "skills": [
           {
               "skill_id": ObjectId("..."),
               "level": "expert"
           }
       ]
   }

6. employees collection:
   {
       "_id": ObjectId("..."),
       "name": "Alice Johnson",
       "email": "alice@example.com",
       "applicant_id": ObjectId("..."),
       "created_at": datetime,
       "skills": [
           {
               "skill_id": ObjectId("..."),
               "level": "expert"
           }
       ]
   }

7. helpdesk_tickets collection:
   {
       "_id": ObjectId("..."),
       "name": "CRM login keeps failing",
       "description": "User gets a 500 error when clicking login",
       "state": "new",
       "priority": 2,
       "product_id": ObjectId("..."),
       "partner_name": "Acme Corp",
       "partner_email": "support@acme.com",
       "assigned_employee_id": ObjectId("..."),
       "created_at": datetime,
       "closed_at": null
   }
"""

def init_db():
    """
    Initialize indexes in MongoDB collections to ensure constraints
    analogous to SQL primary/unique keys.
    """
    try:
        # Check connection
        client.admin.command('ping')
        print("Connected to MongoDB successfully.")
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        return

    # Create unique constraints
    db.skill_types.create_index([("name", ASCENDING)], unique=True)
    db.skills.create_index([("name", ASCENDING)], unique=True)
    db.products.create_index([("reference", ASCENDING)], unique=True, sparse=True)
    db.employees.create_index([("applicant_id", ASCENDING)], unique=True, sparse=True)
    
    print("MongoDB indexes created successfully.")
