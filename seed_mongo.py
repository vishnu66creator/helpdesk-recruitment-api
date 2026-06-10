"""
MongoDB Database Seeding Script
=============================
Cleans all collections, sets up indexes, and populates mock data to test the system.
"""

from datetime import datetime
from bson import ObjectId
from app.models.database import db, init_db, SkillLevel, TicketState, ApplicantStage

def seed_data():
    print("Initializing Database...")
    init_db()

    # 1. Clean existing collections
    print("Cleaning collections...")
    db.skill_types.delete_many({})
    db.skills.delete_many({})
    db.products.delete_many({})
    db.job_positions.delete_many({})
    db.applicants.delete_many({})
    db.employees.delete_many({})
    db.helpdesk_tickets.delete_many({})

    # 2. Seed Skill Types
    print("Seeding Skill Types...")
    tech_id = db.skill_types.insert_one({
        "name": "Technical Support",
        "description": "Hard technical skills like programming and networking",
        "created_at": datetime.utcnow()
    }).inserted_id

    soft_id = db.skill_types.insert_one({
        "name": "Soft Skills",
        "description": "Communication, empathy, and customer service skills",
        "created_at": datetime.utcnow()
    }).inserted_id

    # 3. Seed Skills
    print("Seeding Skills...")
    python_id = db.skills.insert_one({
        "name": "Python",
        "skill_type_id": str(tech_id),
        "created_at": datetime.utcnow()
    }).inserted_id

    sql_id = db.skills.insert_one({
        "name": "SQL Databases",
        "skill_type_id": str(tech_id),
        "created_at": datetime.utcnow()
    }).inserted_id

    networking_id = db.skills.insert_one({
        "name": "Networking",
        "skill_type_id": str(tech_id),
        "created_at": datetime.utcnow()
    }).inserted_id

    empathy_id = db.skills.insert_one({
        "name": "Customer Empathy",
        "skill_type_id": str(soft_id),
        "created_at": datetime.utcnow()
    }).inserted_id

    listening_id = db.skills.insert_one({
        "name": "Active Listening",
        "skill_type_id": str(soft_id),
        "created_at": datetime.utcnow()
    }).inserted_id

    # 4. Seed Products
    print("Seeding Products...")
    # Product 1: Cloud Database
    cloud_db_id = db.products.insert_one({
        "name": "Cloud Database Engine",
        "description": "Managed cloud database engine supporting SQL and Python drivers",
        "reference": "PROD-DB-01",
        "active": True,
        "created_at": datetime.utcnow(),
        "required_skills": [
            {
                "_id": ObjectId(),
                "skill_id": str(python_id),
                "min_level": SkillLevel.intermediate,
                "is_mandatory": True
            },
            {
                "_id": ObjectId(),
                "skill_id": str(sql_id),
                "min_level": SkillLevel.advanced,
                "is_mandatory": True
            }
        ]
    }).inserted_id

    # Product 2: Customer CRM Portal
    crm_id = db.products.insert_one({
        "name": "Enterprise CRM Suite",
        "description": "Customer Relationship Management portal",
        "reference": "PROD-CRM-99",
        "active": True,
        "created_at": datetime.utcnow(),
        "required_skills": [
            {
                "_id": ObjectId(),
                "skill_id": str(empathy_id),
                "min_level": SkillLevel.intermediate,
                "is_mandatory": True
            },
            {
                "_id": ObjectId(),
                "skill_id": str(listening_id),
                "min_level": SkillLevel.beginner,
                "is_mandatory": True
            }
        ]
    }).inserted_id

    # 5. Seed Job Positions
    print("Seeding Job Positions...")
    db_support_job_id = db.job_positions.insert_one({
        "title": "Cloud Database Support Engineer",
        "product_id": str(cloud_db_id),
        "created_at": datetime.utcnow()
    }).inserted_id

    crm_support_job_id = db.job_positions.insert_one({
        "title": "CRM Support Specialist",
        "product_id": str(crm_id),
        "created_at": datetime.utcnow()
    }).inserted_id

    # 6. Seed Applicants
    print("Seeding Applicants...")
    # Alice (Perfect match for DB position: Python Intermediate, SQL Advanced)
    alice_id = db.applicants.insert_one({
        "name": "Alice Cooper",
        "email": "alice@example.com",
        "phone": "+1-555-0101",
        "stage": ApplicantStage.first_interview,
        "job_position_id": str(db_support_job_id),
        "match_score": 100.0,
        "created_at": datetime.utcnow(),
        "skills": [
            {"_id": ObjectId(), "skill_id": str(python_id), "level": SkillLevel.intermediate},
            {"_id": ObjectId(), "skill_id": str(sql_id), "level": SkillLevel.advanced}
        ]
    }).inserted_id

    # Bob (Partial match for DB position: Python Intermediate, SQL Beginner - missing advanced SQL)
    bob_id = db.applicants.insert_one({
        "name": "Bob Vance",
        "email": "bob@example.com",
        "phone": "+1-555-0202",
        "stage": ApplicantStage.new,
        "job_position_id": str(db_support_job_id),
        "match_score": 50.0,  # Matches python but not SQL
        "created_at": datetime.utcnow(),
        "skills": [
            {"_id": ObjectId(), "skill_id": str(python_id), "level": SkillLevel.intermediate},
            {"_id": ObjectId(), "skill_id": str(sql_id), "level": SkillLevel.beginner}
        ]
    }).inserted_id

    # Charlie (Already hired CRM Specialist candidate)
    charlie_app_id = db.applicants.insert_one({
        "name": "Charlie Chaplin",
        "email": "charlie@example.com",
        "phone": "+1-555-0303",
        "stage": ApplicantStage.hired,
        "job_position_id": str(crm_support_job_id),
        "match_score": 100.0,
        "created_at": datetime.utcnow(),
        "skills": [
            {"_id": ObjectId(), "skill_id": str(empathy_id), "level": SkillLevel.expert},
            {"_id": ObjectId(), "skill_id": str(listening_id), "level": SkillLevel.advanced}
        ]
    }).inserted_id

    # 7. Seed Employees
    print("Seeding Employees...")
    # Charlie is an active employee (hired from applicant Charlie)
    charlie_emp_id = db.employees.insert_one({
        "name": "Charlie Chaplin",
        "email": "charlie@example.com",
        "applicant_id": str(charlie_app_id),
        "created_at": datetime.utcnow(),
        "skills": [
            {"_id": ObjectId(), "skill_id": str(empathy_id), "level": SkillLevel.expert},
            {"_id": ObjectId(), "skill_id": str(listening_id), "level": SkillLevel.advanced}
        ]
    }).inserted_id

    # Let's seed another existing support engineer (Dave, strong SQL and Python)
    dave_emp_id = db.employees.insert_one({
        "name": "Dave Grohl",
        "email": "dave@example.com",
        "applicant_id": None,
        "created_at": datetime.utcnow(),
        "skills": [
            {"_id": ObjectId(), "skill_id": str(python_id), "level": SkillLevel.expert},
            {"_id": ObjectId(), "skill_id": str(sql_id), "level": SkillLevel.advanced},
            {"_id": ObjectId(), "skill_id": str(networking_id), "level": SkillLevel.intermediate}
        ]
    }).inserted_id

    # 8. Seed Helpdesk Tickets
    print("Seeding Tickets...")
    db_ticket_id = db.helpdesk_tickets.insert_one({
        "name": "Database connection times out on concurrent queries",
        "description": "The client driver throws a timeout exception when executing more than 50 queries simultaneously.",
        "state": TicketState.new,
        "priority": 3,
        "product_id": str(cloud_db_id),
        "partner_name": "Initech Corp",
        "partner_email": "admin@initech.com",
        "assigned_employee_id": None,
        "created_at": datetime.utcnow(),
        "closed_at": None
    }).inserted_id

    crm_ticket_id = db.helpdesk_tickets.insert_one({
        "name": "Unable to load sales dashboard",
        "description": "The CRM dashboard hangs on load and displays a loading spinner forever.",
        "state": TicketState.in_progress,
        "priority": 2,
        "product_id": str(crm_id),
        "partner_name": "Dunder Mifflin",
        "partner_email": "michael@dundermifflin.com",
        "assigned_employee_id": str(charlie_emp_id),
        "created_at": datetime.utcnow(),
        "closed_at": None
    }).inserted_id

    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_data()
