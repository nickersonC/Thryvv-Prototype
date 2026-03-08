# Thryvv Administrative Dashboard

## Overview

The Thryvv Asministrative Dashboard provides the high-value organizational insight layer for the Thryvv wellness platform. It is designed to provide HR Directors and Associates with aggregated, anonymized insights into employee sentiment and engagement, supporting data driven decision making while strictly adhering to "POPI-first" privacy constraints.

This repository contains the technical infrastructure required to prototype and evolve this insight layer. Utilizing sample and mocked data, the project focuses on:

1. Defining a data model for anonymized wellness engagment which factors in engagement frequency, prompt or programme completion, dominant themes (e.g. stress, motivation), and returns behavior overtime.

2. Prototyping an internal organisation dashboard that provides visulization of data such as engagment trends, content or prompt format performing the best, and high-level cohort patterns without revealing individual data.

3. Demonstrating how this insight layer could support B2B decision-making by highlighting engagement spikes/drops, identifying effective interventions, and surfacing meaningfull patterns found within engagement data.

## Tech Stack

- **Frontend:** React (Vite)
- **Backend:** Django + Django REST Framework (DRF)
- **Database:** PostgreSQL
- **Architecture:** Model-View-Controller (MVC)

## Directory Structure

```text
backend/                # Django Project (Controller & Model)
│   ├── core/               # Project Settings
│   ├── analytics/          # App for wellness metrics
│   ├── .env                # Environment Variables (NOT TRACKED BY GIT)
│   ├── manage.py
│   └── requirements.txt
frontend/               # React App (View)
│   ├── src/
│   │   ├── components/     # UI Components (Login, Charts)
│   │   └── services/       # API Connectors
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Setup Instructions

Follow these steps sequentially to initialize the project after cloning the repository.

### Phase 1: Database Initialization (PostgreSQL)

Before running the code, establish the database to store engagement metrics.

1. Ensure PostgreSQL is installed on your system.
2. Open your terminal or PostgreSQL interface (e.g., pgAdmin, psql).
3. Run the following SQL commands:

```sql
CREATE DATABASE thryvv_db;
CREATE USER thryvv_admin WITH PASSWORD 'wellness2024';
GRANT ALL PRIVILEGES ON DATABASE thryvv_db TO thryvv_admin;

-- CRITICAL for Postgres 15+: Allow user to create tables in public schema
GRANT ALL ON SCHEMA public TO thryvv_admin;
ALTER USER thryvv_admin CREATEDB;
```

> **Note:** Replace `'wellness2024'` with your own secure password. Remember to use the same password in the `.env` file.

### Phase 2: Backend Setup (Django)

#### Create virtual environment

From the repository root, navigate to the backend folder and create a virtual environment:

```bash
cd backend
python -m venv venv
```

#### Activate the virtual environment

```bash
# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

You should see `(venv)` appear in your terminal prompt.

#### Install dependencies

The `requirements.txt` file already includes all necessary packages. Install them with:

```bash
pip install -r requirements.txt
```

This installs:

- `django` - Web framework
- `djangorestframework` - REST API toolkit
- `django-cors-headers` - CORS handling
- `psycopg2-binary` - PostgreSQL adapter
- `python-dotenv` - Environment variable management

#### Configure environment variables

Create a `.env` file in the `backend/` folder (same level as `manage.py`).

**Important:** This file contains sensitive information and is **NOT tracked by Git**.

Add the following configuration:

```ini
# Database Configuration
DB_NAME=thryvv_db
DB_USER=thryvv_admin
DB_PASSWORD=wellness2024
DB_HOST=localhost
DB_PORT=5432

# Django Security
SECRET_KEY=django-insecure-dev-key-change-this-in-production
DEBUG=True
```

> **Security Note:** In production, use a strong, randomly generated `SECRET_KEY` and set `DEBUG=False`.

#### Initialize the database

Set up your database schema by running Django migrations:

```bash
python manage.py migrate
```

This will create all necessary tables in PostgreSQL and set up relationships and constraints.

#### Create admin user

```bash
python manage.py createsuperuser
```

Follow the prompts to set:

- Username (e.g., `admin`)
- Email (optional)
- Password

#### Run the backend server

```bash
python manage.py runserver
```

Backend is now active at **http://127.0.0.1:8000/**

#### Optional: Populate database with mock data

To generate sample data for testing and development:

```bash
python analytics/populate_table.py
```

The populator now supports CLI options for larger and reproducible datasets:

```bash
python analytics/populate_table.py --help
```

Available options:

- `--days` Number of days of historical data to generate (default: `730`)
- `--users-per-company` Number of users created per company (default: `28`)
- `--seed` Random seed for deterministic generation (default: `42`)
- `--reset` Deletes existing analytics demo data before seeding
- `--companies` Number of companies

Example commands:

```bash
# Default: 2 years of data, multi-company, deterministic seed
python analytics/populate_table.py

# Fresh reseed with heavier volume
python analytics/populate_table.py --reset --days 730 --users-per-company 35

# Shorter dataset for quick local testing
python analytics/populate_table.py --days 120 --users-per-company 12 --seed 7

# 3-year reseed with small company/user footprint
python analytics/populate_table.py --reset --days 1095 --users-per-company 4 --companies 2 --seed 42

# 3-year reseed (same parameters)
python analytics/populate_table.py --reset --days 1095 --users-per-company 4 --companies 2 --seed 42
```

This script will:

- Create multiple companies and users with different organizational profiles
- Generate logical behavioral data (check-ins, activity, sentiment, burnout, community, events)
- Span the generated timeline across the configured historical window (default: 2 years)
- Populate dashboard-friendly aggregates for analytics visualization

**Note:** Run this after `python manage.py migrate` to ensure the schema is ready. The virtual environment must be activated.

#### Refresh materialized views (Optional - Dashboard Performance)

For analytics dashboards with large datasets, refresh materialized views to optimize query performance:

```bash
python manage.py refresh_materialized_views
```

This command is optional for development but recommended for production environments using cached aggregates. Can be scheduled daily via cron for automatic updates.

### Phase 3: Frontend Setup (React)

#### Navigate to frontend folder

Open a **new terminal** window, navigate to the project root, then go to the frontend folder:

```bash
cd frontend
```

#### Install dependencies

The `package.json` already includes all required packages. Install them with:

```bash
npm install
```

This installs:

- `react` & `react-dom` - Core React libraries
- `axios` - HTTP client for API calls
- `react-router-dom` - Client-side routing
- `vite` - Build tool and dev server

#### Run the frontend server

```bash
npm run dev
```

Frontend is now active at **http://localhost:5173/**

## MVC Connectivity Logic

This project uses a decoupled MVC pattern:

### Model (Data Layer)

- **Location:** [backend/analytics/models.py](backend/analytics/models.py)
- **Function:** Defines `DailyWellnessMetric` and `Company` models. Interacts directly with PostgreSQL.

### View (Presentation Layer)

- **Location:** [frontend/src/](frontend/src/)
- **Function:** Renders the HR Dashboard using React components. Requests data via API calls and strictly handles display logic.

### Controller (Business Logic)

- **Location:** [backend/analytics/views.py](backend/analytics/views.py)
- **Function:** REST API endpoints. Receives requests from React, processes authentication, queries the Model, aggregates data (anonymization), and returns JSON responses.

## Troubleshooting

### 1. PostgreSQL: "Permission denied for schema public"

**Symptom:** Running `python manage.py migrate` fails with a permission error.

**Cause:** Newer versions of PostgreSQL (v15+) do not grant CREATE permissions on the `public` schema by default.

**Solution:**

1. Log in to PostgreSQL as superuser:

   ```bash
   psql -U postgres
   ```

2. Connect to the database:

   ```sql
   \c thryvv_db
   ```

3. Grant permissions:

   ```sql
   GRANT ALL ON SCHEMA public TO thryvv_admin;
   ```

4. Exit psql:
   ```sql
   \q
   ```

### 2. Database Connection Error

**Symptom:** Django cannot connect to PostgreSQL database.

**Common causes:**

- PostgreSQL service is not running
- Incorrect credentials in `.env` file
- Database `thryvv_db` does not exist

**Solution:**

1. Verify PostgreSQL is running:

   ```bash
   # Windows (in Services or PowerShell):
   Get-Service postgresql*

   # Mac/Linux:
   sudo service postgresql status
   ```

2. Check your `.env` file matches the database credentials you created.

3. Verify the database exists:
   ```bash
   psql -U postgres -c "\l"
   ```

### 3. Port Already in Use

**Symptom:** Backend or frontend fails to start because port is already in use.

**Solution:**

- **Backend (port 8000):** Stop any other Django servers or change the port:

  ```bash
  python manage.py runserver 8001
  ```

- **Frontend (port 5173):** Stop any other Vite servers or change the port in `vite.config.js`.

## Contributing

To ensure a consistent, scalable, and high-quality development workflow, all contributers should adhere to the following guidelines.

### 1. Workflow

All work must originate from a user story within Jira.

Each story should include:

- A clear formatted user story or problem statement for issues
- Acceptance criterea
- Any extra technical notes, constraints, or dependencies needed to be added

**Work should only begin when assigned the issue through Jira**

## 2. Branching Strategy (Git Flow)

We use **Git Flow** for all sprints **after the initial setup**.

### Primary Branches

- `main` — Production-ready code
- `sprintX` — The development for the current sprint number X

### Supporting Branches

- `feature/<ticket-number>-short-description`
- `bugfix/<ticket-number>-short-description`
- `release/<version>`

### Branching Rules

1. Create new branches **from `sprintX`**.
2. Always include the **ticket number** in branch names.
3. Commit frequently with clear, descriptive messages.
4. Open a **Pull Request (PR)** into `sprintX` when work is complete.
5. All PRs into sprintX must receive **at least two reviewer approval**.
6. During a release cycle, `sprintX` merges into `main` following Git Flow conventions.

## 3. Pull Request Requirements

Each PR must include:

- A description or link to the corresponding Jira issue/story
- A summary of changes
- Step-by-step testing instructions if nessasary
- Screenshots or recordings for UI-related changes if significant
- Notes on database significant changes such as new relations or removing old relations

### General

- Never commit `.env` files or similar "secrets".
- Follow the latest style conventions for any dependencies such as React or Django.
- Ensure code is readable, documented/commented, and modular.
- Finished features should not have any commented out code, or unused imports.
- Test your code locally before opening a PR, and validate endpoints through Postman if needed.
- When commiting code adhere to this convention https://www.conventionalcommits.org/en/v1.0.0/.
