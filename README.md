# Thryvv Administrative Dashboard

## Overview

This repository contains the technical infrastructure for the Thryvv wellness platform's administrative dashboard. It is designed to provide HR Directors and Associates with aggregated, anonymized insights into employee sentiment and engagement, strictly adhering to "POPI-first" privacy constraints.

## Tech Stack

- **Frontend:** React (Vite)
- **Backend:** Django + Django REST Framework (DRF)
- **Database:** PostgreSQL
- **Architecture:** Model-View-Controller (MVC)

## Directory Structure

```text
thryvv-dashboard/
├── backend/                # Django Project (Controller & Model)
│   ├── core/               # Project Settings
│   ├── analytics/          # App for wellness metrics
│   └── manage.py
├── frontend/               # React App (View)
│   ├── src/
│   │   ├── components/     # UI Components (Login, Charts)
│   │   └── services/       # API Connectors
│   └── package.json
└── README.md
```

## Setup Instructions

Follow these steps sequentially to initialize the project.

### Phase 1: Database Initialization (PostgreSQL)

Before running the code, establish the database to store engagement metrics.

1. Open your terminal or PostgreSQL interface (e.g., pgAdmin).
2. Run the following SQL commands:

```sql
CREATE DATABASE thryvv_db;
CREATE USER thryvv_admin WITH PASSWORD 'wellness2024';
GRANT ALL PRIVILEGES ON DATABASE thryvv_db TO thryvv_admin;
-- For Postgres 15+ ensuring schema permissions:
GRANT ALL ON SCHEMA public TO thryvv_admin;
ALTER USER thryvv_admin CREATEDB;
```

### Phase 2: Backend Setup (Django)

#### Create directory & environment

```bash
mkdir backend && cd backend
python -m venv venv

# Activate Environment:
# Mac/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate
```

#### Install dependencies

Create a requirements.txt file with the following content:

```text
django
djangorestframework
django-cors-headers
psycopg2-binary
```

Then run:

```bash
pip install -r requirements.txt
```

#### Initialize project

```bash
django-admin startproject core .
python manage.py startapp analytics
```

#### Database migration

Apply the data models to your PostgreSQL database:

```bash
python manage.py makemigrations
python manage.py migrate
```

#### Create admin user

```bash
python manage.py createsuperuser
# Follow prompts to set username (e.g., 'admin') and password
```

#### Run controller

```bash
python manage.py runserver
```

Backend is now active at http://127.0.0.1:8000/

### Phase 3: Frontend Setup (React)

#### Initialize frontend

Open a new terminal, navigate to the project root, and run:

```bash
npm create vite@latest frontend -- --template react
cd frontend
```

#### Install libraries

```bash
npm install axios react-router-dom
```

#### Run view

```bash
npm run dev
```

Frontend is now active at http://localhost:5173/

## MVC Connectivity Logic

This project uses a decoupled MVC pattern:

### Model (Data Layer)

- **Location:** backend/analytics/models.py
- **Function:** Defines `DailyWellnessMetric` and `Company`. Interacts directly with PostgreSQL.

### View (Presentation Layer)

- **Location:** frontend/src/
- **Function:** Renders the HR Dashboard. It requests data via API calls and strictly handles display logic.

### Controller (Business Logic)

- **Location:** backend/analytics/views.py
- **Function:** REST API endpoints. Receives requests from React, processes authentication, queries the Model, aggregates data (anonymization), and returns JSON.
