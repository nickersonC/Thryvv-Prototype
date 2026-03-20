# Release Plan — Sprint 2

## Release Name
**Authentication & Analytics Expansion Release**

---

# 1. Release Objectives (SMART)

This sprint builds on the dashboard foundation from Sprint 1 by introducing **user authentication, improved analytics capabilities, and expanded dashboard functionality**. The release focuses on enabling real user access, strengthening backend infrastructure for analytics queries, and adding several new dashboard visualizations.

## Primary Objectives

### 1. Implement Secure User Authentication
Introduce authentication mechanisms that allow company users to securely access dashboard data.

**Success Criteria**
- Users can log in using company-based authentication 
- Users can log out successfully 
- Authentication integrates correctly between frontend and backend 
- User session management functions without errors 

---

### 2. Expand Dashboard Analytics Capabilities
Introduce additional analytics metrics and visualizations to provide richer insight into employee wellbeing indicators.

**Success Criteria**
- Dashboard includes new metric cards and charts 
- Aggregate statistics update correctly when time interval changes 
- Charts display correctly even when no data is available 
- API calls support new metrics and handle null values safely 

---

### 3. Improve Dashboard Architecture & Modularity
Refactor and modularize frontend and backend components to improve maintainability and scalability.

**Success Criteria**
- Dashboard components reorganized into modular structure 
- Cards and visualizations share consistent design and styling 
- Controller logic integrates across dashboard components 
- Data fetching is centralized where appropriate 

---

### 4. Strengthen Backend Data Infrastructure
Improve database design and backend services to support scalable analytics queries and long-term data storage.

**Success Criteria**
- Database migrated to **TimescaleDB hypertables** for efficient time-series data 
- Backend APIs support time-interval queries and aggregated statistics 
- Mock data generation expanded to support long-term analytics testing 

---

## Metrics for Measurement
The release will be evaluated using:
- Successful login and logout functionality 
- Dashboard analytics render correctly for multiple metrics 
- API calls return correct aggregated data 
- Charts gracefully handle missing or empty datasets 
- No critical bugs affecting authentication or analytics functionality 

---

# 2. Release Scope

Sprint 2 expands the dashboard system to support **authenticated users and richer analytics features**, while improving the underlying architecture.

## Included Features

### Company-Based Authentication & Security
A full login system that allows users to securely access the dashboard.
- **Login authentication** for company users 
- **Backend verification** of credentials 
- **Session handling** between frontend and backend 
- **Logout functionality**
- **Token auth** via rest_framework.authtoken

---

### Responsive Design & Navigation
Improved navigation system to ensure accessibility across various device sizes.
- **Disappearing Sidebar:** Navigation bar now intelligently hides on smaller breakpoints to maximize screen real estate.
- **Hamburger Menu:** Introduced a functional hamburger menu for mobile and tablet views to toggle navigation.
- **Fluid Layout:** Improved spacing and layout consistency across the dashboard for mobile responsiveness.

---

### Updated Database Architecture
- **TimescaleDB Hypertables:** Using columnar databases for faster retrieval of analytical data, matching the pre-existing MVP architecture of the founder’s consumer dashboard.
- **Updated Data Populator:** Revamped mock data population tool capable of generating granular analytical data with new CLI options.

---

### Expanded Dashboard Analytics
New analytics metrics and visualizations were added to improve insight into employee engagement and burnout indicators.
- **New Metrics:** Active users aggregation and course completion statistics.
- **Performance:** Summarized analytical endpoints for faster chart loading.
- **Interactivity:** Granularity-aware trend graph behavior.

---

### Burnout Risk Visualization
A new **burnout card with line chart visualization** implemented on the dashboard.
- Displays burnout-related trends over time.
- Integrates with dashboard time slicer.
- Uses controller logic for backend data retrieval.

---

### Trending Keywords Card
A dashboard card displaying **trending keywords related to employee wellbeing discussions**.
- Modular card component with consistent styling.
- Surfaces emerging topics reflecting employee concerns.

---

### Pie Chart Data Query Improvements (Observer Pattern)
Refactored data fetching using the **Observer design pattern** to improve architecture.
- **Context Provider:** Lifted `TimeInterval` into a context provider; children subscribe via `useContext`.
- **Smart Fetching:** Wrapped fetch functions in `useQuery` (subscribing to the provider) to allow components to remain "dumb" while auto-re-rendering on changes.
- **Caching:** Implemented caching to minimize redundant calls to the database.

---

### Aggregate Statistics Backend
Expanded backend APIs supporting aggregated dashboard metrics.
- Time interval coordination between frontend and backend.
- Updated API documentation for usage.

---

### UI/UX Improvements
- **Modular Card System:** Centralized styling and design logic.
- **Asset Management:** Centralized vector asset storage.
- **Skeleton States:** Implemented loading/skeleton states for charts when no data is available.

---

## Excluded Features
- Role-based permission levels 
- Production deployment 
- Advanced predictive analytics 

---

## Bug Fixes
- Merge conflict resolutions across feature branches 
- UI fixes related to chart rendering 
- Controller integration bugs 
- Minor code refactoring to improve maintainability

---

## Non-Functional Requirements
- **Modular Architecture:** Clean separation of concerns in frontend components.
- **Scalability:** TimescaleDB design optimized for time-series analytics.
- **Responsiveness:** Full UI support for mobile, tablet, and desktop viewports.
- **Reliability:** Graceful handling of missing or null data points.

---

# 3. Dependencies and Limitations

## Frontend
- React framework 
- Chart visualization libraries 

## Backend
- Django framework 
- TimescaleDB (PostgreSQL extension for time-series data) 
- psycopg2-binary & python-dotenv
- Token auth (Rest Framework)

---

## Limitations
- Uses simulated or generated data rather than real company datasets.
- Authentication is limited to basic login without advanced permission roles.
- Analytics metrics are exploratory and not yet validated for production use.

---

# 4. Deliverable Outcome

By the end of Sprint 2, the system demonstrates:
- Secure **user authentication and session management**.
- Expanded **dashboard analytics and visualizations**.
- Functional **responsive design** supporting mobile and tablet users.
- Improved **backend infrastructure for time-series data**.

This release transitions the system from a **static dashboard prototype** to a **functional analytics platform with authenticated access**, preparing the system for future expansion in analytics depth and production readiness.