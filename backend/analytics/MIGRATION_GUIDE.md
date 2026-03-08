# MVP Database Migration Guide

## Overview

This guide provides instructions to migrate your PostgreSQL database to support the Thryvv MVP schema with:

- Normalized emotions and burnout risk tracking
- User profile fields (age_range, employment_category, location, gender)
- Baseline check-in functionality
- Dynamic aggregations

---

## Prerequisites

- **PostgreSQL 14+** (tested with PostgreSQL 14/15)
- **TimescaleDB 2.0+** extension
- **psql** command-line tool

---

## 🚀 Migration Steps

### Step 1: Install TimescaleDB Extension

#### Windows (PowerShell)

```powershell
# Download installer from:
# https://www.tigerdata.com/docs/self-hosted/latest/install/installation-windows

# Follow GUI installer, then restart PostgreSQL service
# After restart, open psql and run:
CREATE EXTENSION IF NOT EXISTS timescaledb;
```

#### macOS (Homebrew)

```
brew install timescaledb
timescaledb-tune --quiet --yes
brew services restart postgresql
```

#### Verify Installation

```
psql -U your_username -d your_database_name
SELECT extversion FROM pg_extension WHERE extname = 'timescaledb';
```

Should return version 2.x.x

---

### Step 2: Apply Database Migrations

From the backend folder:

```
python manage.py migrate
```

This creates all necessary tables and seeds reference data.

---

### Step 3: Verify Schema

Connect to your database:

```
psql -U your_username -d your_database_name
```

Check emotions table:

```sql
SELECT COUNT(*) FROM emotions WHERE is_active = TRUE;
```

Check burnout risk levels:

```sql
SELECT id, name, severity_order FROM burnout_risk_levels ORDER BY severity_order;
```

---

## ✅ Migration Complete

Your database is now ready for the MVP. Reference tables (emotions, burnout_risk_levels) are automatically seeded during migration.
