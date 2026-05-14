# TI Platform — Full Stack Engineering Suite

## Structure
```
TI_Platform/
├── backend/
│   ├── app.py              ← Flask backend (all APIs)
│   ├── house_plans.csv     ← House plan data
│   └── requirements.txt    ← Python packages
├── frontend/
│   ├── index.html          ← Main AI chat (House Plan AI)
│   ├── images/             ← House plan images
│   └── page/
│       ├── boq_ai/         ← BOQ AI (Claude-powered)
│       ├── field_team/     ← Field Team Management
│       ├── smart_planex/   ← 3-book engineering library + AI
│       ├── job/            ← Job Center (with 200 Q&A book)
│       ├── library/        ← General library
│       ├── news/           ← News
│       ├── estate/         ← ENGINex Estate
│       ├── club/           ← ENGINex Club
│       ├── materials/      ← Materials
│       └── album/          ← Course
├── install_dependencies.bat ← Run first (installs all Python packages)
└── start_server.bat         ← Run to start the server
```

## Setup Instructions

### Step 1: Install Dependencies
Double-click `install_dependencies.bat`

### Step 2: Set Your API Key
Edit `start_server.bat` and replace `your_anthropic_api_key_here` with your real Anthropic API key.

### Step 3: Start the Server
Double-click `start_server.bat`

### Step 4: Open the App
Open your browser and go to: **http://localhost:5000**

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/chat | House Plan AI (Gemini-based) |
| POST | /api/boq/chat | BOQ AI (Claude-powered) |
| GET/POST | /api/field/projects | Field projects CRUD |
| GET/POST | /api/field/staff | Staff management CRUD |
| GET/POST | /api/field/tasks | Task management CRUD |
| GET/POST | /api/field/reports | Daily site reports CRUD |
| GET | /api/field/summary | Dashboard statistics |
| GET | /api/statistics | House plan stats |
| GET | /api/health | Health check |

---

## Features

### 🏠 Main AI (House Plan AI)
- Search house plans by size
- Compare plans
- Recommend based on family size
- Gemini AI integration

### 🧮 BOQ AI (NEW - Claude Powered)
- Bill of Quantities calculations
- Based on Iraqi Engineering Standards
- Step-by-step formulas
- Foundation, columns, slabs, finishes, steel

### 👷 Field Team Management (NEW)
- Project management with budget/timeline
- Staff roster with roles and salaries
- Task assignment and progress tracking
- Daily site reports (weather, work done, issues, plan)

### 📚 Smart Planex (NEW)
- 3 engineering books in one place:
  1. BOQ Engineering Booklet (Kurdish/Iraqi Standards)
  2. 200 Q&A on Practical Civil Engineering Works
  3. International Building Code 2021
- AI-powered Q&A for all 3 books

### 💼 Job Center
- Find construction jobs
- Features "200 Q&A" book reference
