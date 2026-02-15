# Release Plan — Sprint 1

## Release Name
**Dashboard Foundation Release (Time Slicer + Card Architecture)**

---

# 1. Release Objectives (SMART)

This release delivers the **first functional dashboard foundation** that demonstrates core data flow, UI architecture, and reusable components used across the system.

## Primary Objectives

### 1. Demonstrable Dashboard Prototype
Develop a working overview dashboard page that showcases:

- A functional **time slicer selector**
- At least two reusable **card components**
- UI interactions consistent with the mockup design

**Success Criteria**
- Dashboard renders correctly
- Time slicer updates displayed data
- Components follow reusable architecture
- Ready for demo presentation

---

### 2. Foundational Data Infrastructure
Design and implement a database schema and mock data pipeline that supports dashboard data needs.

**Success Criteria**
- Database schema supports time-based queries
- Mock data can be generated and queried
- Data accessible through backend controller logic

---

### 3. Reusable Component & Controller Architecture
Develop reusable controller logic and component structure that will scale across future dashboards.

**Success Criteria**
- Centralized control layer handles data fetching
- Card components accept dynamic data inputs
- Architecture reusable across multiple dashboard pages

---

### 4. UI Interaction Framework
Implement core UI interactions required for future features.

**Success Criteria**
- Interactive navigation bar
- Interactive card components
- Time interval selection updates UI state

---

## Metrics for Measurement

The release will be evaluated using:

- Completion of all planned features by deadline
- Successful demonstration during demo meeting
- Core functionality works without major defects
- Components are reusable and modular
- No critical or blocking bugs

---

# 2. Release Scope

This release establishes the **technical and architectural foundation** for all future dashboard functionality.

## Included Features

### Frontend Dashboard UI
- React frontend replicating mockup and Thryvv design style
- Overview dashboard page
- Multiple user views/pages

**Purpose:**  
Provides the visual structure and navigation for future system features.

---

### Time Slicer Selector
A control component that:

- Allows selection of time granularity (week / month / year)
- Emits selected time interval to a centralized control layer
- Triggers data refresh for display components

**Purpose:**  
Enables time-based filtering and dynamic data updates across dashboards.

---

### Reusable Card Component Architecture
Interactive card components that:

- Receive data from the control layer
- Display dynamic information
- Support user interaction

**Purpose:**  
Provides reusable UI building blocks for all dashboards.

---

### Pie Chart Card
A visualization component that:

- Receives data for a selected time interval
- Displays aggregated data as a pie chart

**Purpose:**  
Demonstrates end-to-end data flow from database → controller → UI.

---

### Navigation Components
- Interactive navigation bar
- Non-functional search bar (UI only)

**Purpose:**  
Establishes UI structure for future functionality.

---

### Backend Infrastructure
- Database schema design
- Mock data population system
- Backend controller logic for data retrieval

**Purpose:**  
Provides data access layer required for dashboard features.

---

## Excluded Features
- Functional search implementation
- User authentication/authorization
- Production deployment
- Advanced analytics or reporting features
- Performance optimization

---

## Bug Fixes
None planned (new feature release).

---

## Non-Functional Requirements
- Component reusability and modular architecture
- Clear separation between UI, control layer, and data layer
- Consistent UI with design mockups
- Maintainable and extensible code structure

---

# 3. Dependencies and Limitations

## Frontend
- React libraries

## Backend
- Django framework
- psycopg2-binary (database connectivity)
- python-dotenv (environment configuration)

## Limitations
- Uses mock data only
- Limited production readiness
- Basic interaction scope

---

# 4. Deliverable Outcome

By the end of this release, the system should demonstrate:

- A functional overview dashboard
- Working time-based data filtering
- Reusable UI and data architecture
- End-to-end data pipeline from database to visualization

This release serves as the architectural foundation for all subsequent feature development.
