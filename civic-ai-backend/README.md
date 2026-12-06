# Civic AI Backend

**AI-Powered Civic Problem Detection and Management System**

Civic AI is a Python-based backend application designed to manage civic complaints, monitor IoT devices, detect water leakage, manage road inspection alerts, and provide dashboard statistics and reports.

## Features

- User registration and authentication
- JWT-based authentication and role-based authorization
- Civic complaint management
- IoT device registration and monitoring
- Sensor reading management
- Automatic water leakage detection
- Leakage alert management
- Software-level valve control command APIs
- Device command acknowledgement and result tracking
- Road inspection alert generation and management
- Road inspection assignment and resolution
- Dashboard statistics
- Complaint, leakage, and road inspection reports
- API documentation using Swagger UI

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| MySQL | Relational database |
| SQLAlchemy | ORM |
| Pydantic | Data validation |
| Alembic | Database migrations |
| JWT | Authentication |
| PyMySQL | MySQL connectivity |
| Uvicorn | ASGI server |
| Pytest | Automated testing |

## Project Structure

```text
civic-ai-backend/
│
├── app/
│   ├── core/
│   │   ├── Configuration
│   │   ├── Database
│   │   └── Security
│   │
│   ├── models/
│   │   └── Database models
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   ├── complaints.py
│   │   ├── control.py
│   │   ├── dashboard.py
│   │   ├── devices.py
│   │   ├── iot.py
│   │   ├── leakage.py
│   │   ├── reports.py
│   │   └── road_inspection.py
│   │
│   ├── schemas/
│   │   └── Request and response schemas
│   │
│   ├── services/
│   │   └── Business logic
│   │
│   ├── utils/
│   │   └── Helper functions
│   │
│   └── main.py
│
├── migrations/
│   ├── versions/
│   └── env.py
│
├── tests/
│   ├── test_auth.py
│   ├── test_complaints.py
│   ├── test_complaints_api.py
│   ├── test_control_api.py
│   ├── test_dashboard_api.py
│   ├── test_iot_api.py
│   ├── test_leakage_detection.py
│   ├── test_leakage_road_inspection_integration.py
│   ├── test_reports_api.py
│   ├── test_road_inspection.py
│   └── test_road_inspection_api.py
│
├── .env
├── .env.example
├── alembic.ini
├── requirements.txt
├── create_staff_user.py
└── README.md
```

## User Roles

The application supports three main user roles:

| Role | Description |
|---|---|
| ADMIN | Manages users, devices, complaints, assignments and system operations |
| AUTHORITY | Handles assigned civic issues and authorized monitoring operations |
| CITIZEN | Submits and tracks civic complaints |

Access to protected APIs is controlled through authentication and role-based authorization.

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
```

Navigate to the backend directory:

```bash
cd civic-ai-backend
```

### 2. Create a virtual environment

```powershell
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local `.env` file using the example:

```powershell
Copy-Item .env.example .env
```

Update the `.env` file with your local MySQL credentials and a secure JWT secret.

Example configuration:

```env
APP_NAME=Civic AI Backend
APP_ENV=development
APP_DEBUG=True

DB_HOST=localhost
DB_PORT=3306
DB_USER=civic_ai_user
DB_PASSWORD=your_mysql_password
DB_NAME=civic_ai_db

JWT_SECRET_KEY=your_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Important:** Never upload your actual `.env` file, database password, or JWT secret to a public repository.

### 6. Database Setup

Make sure MySQL Server is installed and running.

Create the database and configure the database user according to your local MySQL setup.

The database name used in the example configuration is:

```text
civic_ai_db
```

### 7. Apply Database Migrations

Run the following command:

```powershell
alembic upgrade head
```

This applies the available Alembic migrations to the configured database.

### 8. Run the Backend Server

```powershell
uvicorn app.main:app --reload
```

The backend server will be available at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI automatically provides interactive API documentation.

**Swagger UI:**

http://127.0.0.1:8000/docs

**ReDoc:**

http://127.0.0.1:8000/redoc

Use Swagger UI to explore and test the available API endpoints.

## API Modules

| Module | Description |
|---|---|
| Authentication | User authentication and JWT |
| Complaints | Civic complaint management |
| Devices | Device management |
| IoT | Sensor readings and device monitoring |
| Leakage | Leakage detection and alerts |
| Control | Software-level device control commands |
| Road Inspection | Inspection alerts, assignment and resolution |
| Dashboard | Dashboard statistics |
| Reports | Complaint, leakage and inspection reports |

## Automated Testing

The project uses Pytest for automated testing.

Run all tests:

```powershell
pytest -v
```

Run an individual test file:

```powershell
pytest tests/test_auth.py -v
```

### Latest Verification Result

The complete backend test suite was successfully executed.

```text
56 collected
56 passed
0 failed

Test execution time: 7.20 seconds
```

The tests cover authentication, complaints, IoT APIs, leakage detection, control commands, road inspection, dashboard and reports.

## Database Migrations

Alembic is used to manage database schema changes.

Apply migrations:

```powershell
alembic upgrade head
```

Check migration history:

```powershell
alembic history
```

Check the current migration:

```powershell
alembic current
```

## Development Notes

- Keep sensitive configuration in `.env`.
- Use `.env.example` as a configuration template.
- Use Alembic for database schema changes.
- Use Pytest to verify changes.
- Follow role-based authorization for protected endpoints.
- Do not expose database credentials or JWT secrets.

## Project Status

**Backend Development:** Completed through Phase 10 final integration and testing preparation.

**Latest Automated Test Status:** 56/56 tests passed.

**API Documentation:** Available through FastAPI Swagger UI.

---

**Project:** Civic AI – AI-Powered Civic Problem Detection and Management System

**Backend Framework:** FastAPI

**Database:** MySQL
