# MVP API Endpoints Documentation

Complete reference for all ViewSets, endpoints, HTTP methods, and purposes.

---

## 1. EmotionViewSet

**Type:** ReadOnlyModelViewSet  
**Model:** Emotion  
**Purpose:** Provides read-only access to emotion reference data (18 predefined emotions)

| Method | Endpoint                           | Purpose                                                 |
| ------ | ---------------------------------- | ------------------------------------------------------- |
| GET    | `/api/emotions/`                   | List all active emotions                                |
| GET    | `/api/emotions/{id}/`              | Get specific emotion details                            |
| GET    | `/api/emotions/?category=positive` | Filter emotions by category (positive/negative/neutral) |

**Response Fields:** `id`, `name`, `category`, `is_active`

---

## 2. BurnoutRiskLevelViewSet

**Type:** ReadOnlyModelViewSet  
**Model:** BurnoutRiskLevel  
**Purpose:** Provides read-only access to burnout risk levels (Low/Medium/High)

| Method | Endpoint                         | Purpose                         |
| ------ | -------------------------------- | ------------------------------- |
| GET    | `/api/burnout-risk-levels/`      | List all burnout risk levels    |
| GET    | `/api/burnout-risk-levels/{id}/` | Get specific risk level details |

**Response Fields:** `id`, `name`, `severity_order`, `display_color`

**Fixed IDs:**

- 1 = Low Risk (green: #22c55e)
- 2 = Medium Risk (orange: #f59e0b)
- 3 = High Risk (red: #ef4444)

---

## 3. BaselineCheckInViewSet

**Type:** ModelViewSet  
**Model:** BaselineCheckIn  
**Purpose:** Core MVP functionality - daily check-ins with mood, energy, and stress tracking

| Method | Endpoint                          | Purpose                            |
| ------ | --------------------------------- | ---------------------------------- |
| GET    | `/api/baseline-checkins/`         | List all check-ins (paginated)     |
| POST   | `/api/baseline-checkins/`         | Create new check-in                |
| GET    | `/api/baseline-checkins/{id}/`    | Get specific check-in with details |
| PUT    | `/api/baseline-checkins/{id}/`    | Update check-in                    |
| PATCH  | `/api/baseline-checkins/{id}/`    | Partially update check-in          |
| DELETE | `/api/baseline-checkins/{id}/`    | Delete check-in                    |
| GET    | `/api/baseline-checkins/summary/` | Get summary of recent check-ins    |
| GET    | `/api/baseline-checkins/trends/`  | Get trend data of check-ins        |

**Create/Update Request Body:**

```json
{
  "user": 1,
  "energy_level": 7,
  "stress_level": 3,
  "emotion_ids": [1, 5, 8],
  "notes": "Feeling good today"
}
```

**Response Fields:**

- `id`, `user`, `checkin_timestamp`
- `energy_level` (1-10), `stress_level` (1-10)
- `mood_emotions` (array), `checkin_emotions` (detailed with position)
- `wellness_score` (calculated: Energy×3.5 + (10-Stress)×3.5 + 30)
- `notes`, `created_at`

**Validation:**

- Energy level: Required, 1-10
- Stress level: Required, 1-10
- Emotions: Required, 1-3 emotions max

---

## 4. UserProfileViewSet

**Type:** ModelViewSet  
**Model:** EndUser  
**Purpose:** Manage user profiles with MVP demographics and consent tracking

| Method | Endpoint                               | Purpose                               |
| ------ | -------------------------------------- | ------------------------------------- |
| GET    | `/api/users/`                          | List all users                        |
| POST   | `/api/users/`                          | Create new user                       |
| GET    | `/api/users/{id}/`                     | Get user profile                      |
| PUT    | `/api/users/{id}/`                     | Update user profile                   |
| PATCH  | `/api/users/{id}/`                     | Partially update user profile         |
| DELETE | `/api/users/{id}/`                     | Delete user                           |
| GET    | `/api/users/me/`                       | Get current user profile              |
| PATCH  | `/api/users/me/`                       | Update demo-mode current user profile |
| PATCH  | `/api/users/{id}/update_demographics/` | Update demographics only              |

**Request Body (Create/Update):**

```json
{
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "company": 1,
  "age_range": "25-34",
  "employment_category": "Manager",
  "location": "Toronto, ON",
  "gender": "Male",
  "data_consent_agreed": true,
  "is_active": true
}
```

**Response Fields:**

- `id`, `email`, `first_name`, `last_name`, `company`
- `age_range`, `employment_category`, `location`, `gender`
- `data_consent_agreed`, `data_consent_date`
- `date_joined`, `last_login`, `is_active`

**Demographics Choices:**

- Age Range: 18-24, 25-34, 35-44, 45-54, 55+
- Employment: Executive, Manager, Individual Contributor, Contractor
- Gender: Male, Female, Non-binary, Prefer not to say

---

## 5. BurnoutAssessmentViewSet

**Type:** ModelViewSet  
**Model:** BurnoutAssessment  
**Purpose:** Track burnout risk assessments over time for trend analysis

| Method | Endpoint                           | Purpose                     |
| ------ | ---------------------------------- | --------------------------- |
| GET    | `/api/burnout-assessments/`        | List all assessments        |
| POST   | `/api/burnout-assessments/`        | Create new assessment       |
| GET    | `/api/burnout-assessments/{id}/`   | Get specific assessment     |
| PUT    | `/api/burnout-assessments/{id}/`   | Update assessment           |
| PATCH  | `/api/burnout-assessments/{id}/`   | Partially update assessment |
| DELETE | `/api/burnout-assessments/{id}/`   | Delete assessment           |
| GET    | `/api/burnout-assessments/recent/` | Get recent assessments      |

**Create/Update Request Body:**

```json
{
  "user": 1,
  "risk_level_id": 2,
  "assessment_source": "self_reported",
  "confidence_score": 0.85,
  "notes": "Feeling overwhelmed with projects"
}
```

**Response Fields:**

- `id`, `user`, `assessed_at`
- `risk_level_id` (write), `risk_level` (read - nested with details)
- `assessment_source` (self_reported, ai_generated, manager_assigned)
- `confidence_score` (0.0-1.0, required for AI assessments)
- `notes`, `created_at`

**Validation:**

- AI-generated assessments must have confidence_score
- Non-AI assessments should not have confidence_score

---

## 6. DailyAggregateViewSet

**Type:** ViewSet (Custom)  
**Purpose:** Compute and return company-level wellness aggregates dynamically (no database storage)

| Method | Endpoint                                                           | Purpose                         |
| ------ | ------------------------------------------------------------------ | ------------------------------- |
| GET    | `/api/daily-aggregate/today/`                                      | Get today's company aggregate   |
| GET    | `/api/daily-aggregate/date/?date=2026-03-05`                       | Get aggregate for specific date |
| GET    | `/api/daily-aggregate/date_range/?start=2026-03-01&end=2026-03-05` | Get aggregates for date range   |

**Query Parameters:**

- `date` - Specific date (YYYY-MM-DD)
- `start` - Start date for range (YYYY-MM-DD)
- `end` - End date for range (YYYY-MM-DD)

**Response Fields (Computed On-Demand):**

```json
{
  "date": "2026-03-05",
  "company": "Company_1",
  "total_users": 20,
  "active_users": 16,
  "participation_rate": 80.0,
  "avg_energy_level": 6.5,
  "avg_stress_level": 4.2,
  "top_emotions": {
    "Happy": 12,
    "Excited": 8,
    "Calm": 7
  },
  "sentiment_distribution": {
    "positive": 10,
    "negative": 3,
    "neutral": 3
  },
  "avg_steps": 8420,
  "avg_active_minutes": 45,
  "avg_sleep_hours": 7.2
}
```

**Note:** All metrics computed dynamically from BaselineCheckIn, PhysicalActivityMetric, and SentimentLog tables. No storage overhead.

---

## 7. SentimentLogViewSet (Available but not registered in routes yet)

**Type:** ModelViewSet  
**Model:** SentimentLog  
**Purpose:** Track AI-powered emotional sentiment from various sources

**Fields:**

- `user`, `logged_at`
- `sentiment_category` (Positive, Negative, Neutral, Mixed)
- `sentiment_score` (-1.0 to 1.0)
- `trigger_source` (daily_checkin, journal_entry, chat_session, community_post)
- `content_snippet`, emotions (nested)

---

## Authentication & Permissions

**Current project mode:** Development mode (no auth required on all registered API routes).

All endpoints in this file are currently callable without token/session auth.

> Note: if auth is re-enabled later, this section should be updated accordingly.

---

## Pagination

List endpoints return paginated results (default 20 items per page):

```json
{
  "count": 100,
  "next": "http://localhost:8000/api/baseline-checkins/?page=2",
  "previous": null,
  "results": [...]
}
```

---

## Error Responses

**400 Bad Request** - Invalid data or validation error

```json
{ "field": ["error message"] }
```

**401 Unauthorized** - Missing or invalid token

```json
{ "detail": "Authentication credentials were not provided." }
```

**404 Not Found** - Resource doesn't exist

```json
{ "detail": "Not found." }
```

**500 Server Error** - Server-side issue

```json
{ "detail": "Internal server error." }
```

---

## Testing Endpoints

Use curl or Postman to test:

```bash
# List emotions (public)
curl http://localhost:8000/api/emotions/

# Create check-in (dev mode: no auth required)
curl -X POST http://localhost:8000/api/baseline-checkins/ \
  -H "Content-Type: application/json" \
  -d '{
    "user": 1,
    "energy_level": 7,
    "stress_level": 3,
    "emotion_ids": [1, 2, 3],
    "notes": "Feeling good"
  }'

# Get company daily aggregate
curl http://localhost:8000/api/daily-aggregate/today/
```

---

## Summary Table

| ViewSet                  | Type                  | Endpoints | Auth                    | Purpose                      |
| ------------------------ | --------------------- | --------- | ----------------------- | ---------------------------- |
| EmotionViewSet           | ReadOnly              | 2         | Optional                | Reference emotion data       |
| BurnoutRiskLevelViewSet  | ReadOnly              | 2         | Optional                | Reference risk levels        |
| BaselineCheckInViewSet   | CRUD + custom actions | 8 methods | Not required (dev mode) | Core MVP check-ins           |
| UserProfileViewSet       | CRUD + custom actions | 9 methods | Not required (dev mode) | User profiles & demographics |
| BurnoutAssessmentViewSet | CRUD + custom actions | 8 methods | Not required (dev mode) | Burnout tracking             |
| DailyAggregateViewSet    | Custom                | 3 methods | Not required (dev mode) | Company wellness aggregates  |

---

**ViewSets:** 6 active, 1 available (SentimentLog)
