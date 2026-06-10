<div align="center">

```
██╗  ██╗███████╗██╗     ██████╗ ██████╗ ███████╗███████╗██╗  ██╗
██║  ██║██╔════╝██║     ██╔══██╗██╔══██╗██╔════╝██╔════╝██║ ██╔╝
███████║█████╗  ██║     ██████╔╝██║  ██║█████╗  ███████╗█████╔╝ 
██╔══██║██╔══╝  ██║     ██╔═══╝ ██║  ██║██╔══╝  ╚════██║██╔═██╗ 
██║  ██║███████╗███████╗██║     ██████╔╝███████╗███████║██║  ██╗
╚═╝  ╚═╝╚══════╝╚══════╝╚═╝     ╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝
```

# 🎫 Helpdesk + Recruitment Skills API

### *Where Support Tickets Meet Smart Hiring*

A **FastAPI + MongoDB** backend that bridges two Odoo modules into one intelligent system —
linking product support to skill-based recruitment.

<br/>

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/atlas)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://docs.pydantic.dev)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-ASGI-499848?style=for-the-badge)](https://www.uvicorn.org)

</div>

---

## 📖 What Is This?

This project combines the logic of **two Odoo modules** into a single, standalone REST API:

| Module | Source | What It Does |
| :--- | :--- | :--- |
| `helpdesk_product` | OCA / Odoo 18.0 | Links a **Product** to a **Support Ticket** |
| `hr_recruitment_skills` | Odoo 19.0 | Tracks **Skills** on **Applicants**, transfers them to **Employees** on hire |

> **The result?** A system where products define the skills their support agents need, applicants are scored against those skills, and tickets are auto-matched to the best-fit employee.

---

## ✨ Key Features

```text
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   🏷️  Product Required Skills                                   │
│       Define what skill level a support agent needs per product │
│                                                                 │
│   🎯  Applicant Match Score  (0% → 100%)                        │
│       Auto-calculated when an applicant applies for a job       │
│                                                                 │
│   🔁  Skill Transfer on Hire                                    │
│       Hiring creates an Employee and copies all skills over     │
│                                                                 │
│   🤖  Smart Agent Suggestion                                    │
│       Given a ticket → returns ranked employees by skill fit    │
│                                                                 │
│   🌐  CORS Support                                              │
│       Ready to connect with any frontend client                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🧠 How the System Thinks

```text
           PRODUCT                        JOB POSITION
              │                                │
              │  requires skills               │  linked to product
              ▼                                ▼
   ProductRequiredSkill              APPLICANT (applies)
    (skill + min_level)                        │
              │                               skill match score
              │◄──────────── compared ────────│
              │                               ▼
              │                         HIRE → EMPLOYEE
              │                         (skills transferred)
              │                               │
              ▼                               ▼
        HELPDESK TICKET  ──► suggest-agents ──► ranked employees
```

---

## 🗂️ Project Structure

Click on any file below to view it directly:

```text
helpdesk_recruitment_api/
│
├── 📄 [main.py](file:///c:/Users/VISHNU/Desktop/helpdesk_recruitment_api/main.py)                  ← API startup, CORS config, router registration
├── 🌱 [seed_mongo.py](file:///c:/Users/VISHNU/Desktop/helpdesk_recruitment_api/seed_mongo.py)            ← Database seeder & index setup
├── 📦 [requirements.txt](file:///c:/Users/VISHNU/Desktop/helpdesk_recruitment_api/requirements.txt)         ← All package dependencies
├── 📘 [README.md](file:///c:/Users/VISHNU/Desktop/helpdesk_recruitment_api/README.md)                ← You are here
│
└── app/
    ├── models/
    │   └── 🗃️  [database.py](file:///c:/Users/VISHNU/Desktop/helpdesk_recruitment_api/app/models/database.py)     ← MongoDB connection + collection index declarations
    ├── schemas/
    │   └── ✅  [schemas.py](file:///c:/Users/VISHNU/Desktop/helpdesk_recruitment_api/app/schemas/schemas.py)      ← Pydantic v2 request/response validation models
    └── routers/
        └── 🔀  [api.py](file:///c:/Users/VISHNU/Desktop/helpdesk_recruitment_api/app/routers/api.py)          ← All route handlers + business logic
```

---

## ⚙️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| Framework | **FastAPI** |
| Database | **MongoDB Atlas** (Cloud) |
| DB Driver | **PyMongo** + dnspython |
| Validation | **Pydantic v2** |
| Server | **Uvicorn** (ASGI) |

---

## 🚀 Getting Started

### Step 1 — Install Dependencies

Install the python requirements using `pip`:
```bash
pip install -r requirements.txt
```

### Step 2 — Configure MongoDB

By default, the application is pre-configured to connect to a shared MongoDB Atlas instance. If you wish to use a different database, override the environment variable:

```bash
# Windows (PowerShell)
$env:MONGO_URI="mongodb+srv://<username>:<password>@cluster.mongodb.net/?appName=Cluster0"

# Linux / macOS
export MONGO_URI="mongodb+srv://<username>:<password>@cluster.mongodb.net/?appName=Cluster0"
```

### Step 3 — Seed the Database

Populate collections with mock database records (skills, products, applicants, tickets, employees) and initialize indexes:

```bash
python seed_mongo.py
```

### Step 4 — Run the Server

Start the ASGI server:
```bash
python -m uvicorn main:app --reload --port 8000
```

> 🟢 Server live at: **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

---

## 📡 API Endpoints

All endpoints are versioned and prefixed with `/api/v1`.

### 🔧 Skills
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/skill-types` | Create a skill category *(e.g. Technical Support)* |
| `GET` | `/skill-types` | List all skill categories |
| `POST` | `/skills` | Add a skill under a category |
| `GET` | `/skills` | List all skills |

---

### 📦 Products
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/products` | Create a product |
| `GET` | `/products` | List active products with required skills |
| `POST` | `/products/{product_id}/required-skills` | Attach a required skill level to a product |

---

### 👔 Recruitment
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/job-positions` | Create a job opening linked to a product |
| `POST` | `/applicants` | Submit an applicant profile — match score auto-calculated |
| `GET` | `/applicants` | List applicants ordered by highest match score |
| `POST` | `/applicants/{applicant_id}/hire` | Hire applicant → creates Employee + transfers skills |

---

### 👨‍💼 Employees
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/employees` | List all employees and their skills |
| `GET` | `/employees/{employee_id}` | Get a specific employee's details |

---

### 🎫 Helpdesk & Smart Assignment
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/tickets` | Open a support ticket linked to a product |
| `GET` | `/tickets/{ticket_id}/suggest-agents` | ⭐ Rank employees by skill match for this ticket |
| `PATCH` | `/tickets/{ticket_id}` | Assign an agent or update ticket state |

---

## 📚 API Documentation

Once the server is running, explore all endpoints interactively:

| Interface | URL |
| :--- | :--- |
| 🟢 **Swagger UI** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) |
| 📘 **ReDoc** | [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc) |

---

## 🔄 Core Business Flow

```text
1. Create a Skill Type        →  e.g. "Networking"
2. Create Skills              →  e.g. "Cisco Routing" under Networking
3. Create a Product           →  e.g. "Cisco Router X200"
4. Attach Required Skills     →  Router X200 needs "Cisco Routing" at Advanced level
5. Create a Job Position      →  "Support Engineer" linked to Router X200
6. Applicant Applies          →  match score auto-calculated (e.g. 85%)
7. Hire the Applicant         →  Employee created, skills transferred automatically
8. Customer Raises Ticket     →  Ticket linked to Router X200
9. Suggest Agents             →  API returns ranked employees by skill fit ✅
```

---

## 👨‍💻 Author

**Vishnu S** — Intern Task
> Built by combining `OCA/helpdesk → helpdesk_product` and `odoo/addons → hr_recruitment_skills` into one unified backend API.

---

<div align="center">

*Built with ❤️ using FastAPI + MongoDB*

</div>
