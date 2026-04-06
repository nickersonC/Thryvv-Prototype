# Release Plan — Sprint 4

## Release Name
**AI Insight Layer, CI/CD & Hosted Deployment Release**

---

# 1. Release Objectives (SMART)

This sprint builds on the multi-page analytics dashboard completed in Sprint 3 by introducing an interactive **View Insights** layer, integrating an **AI-assisted insight and recommendation experience**, expanding selected dashboard metrics, enabling **CI/CD and hosted deployment infrastructure**, and improving maintainability through targeted refactoring and bug fixing. The release focuses on moving the product beyond static dashboard consumption toward a more exploratory and assistive analytics experience where organizational users can inspect trends in more detail, receive AI-supported summaries of what the data may mean, and access the system through a more deployment-ready engineering workflow.

## Primary Objectives

### 1. Deliver an Interactive View Insights Layer
Introduce a dedicated drill-down experience that allows users to inspect dashboard metrics in greater detail through popup and layered insight views.

**Success Criteria**
- Users can open a **View Insights** popup or layer from relevant dashboard components
- The system exposes backend endpoints for insight distributions and trends used by the detailed views
- Detailed insight views render correctly for supported metrics
- Layout adapts appropriately to different metric types and chart needs

---

### 2. Introduce AI-Assisted Insight Interpretation and Recommendation Support
Extend the platform with an AI-powered interface that helps users interact with insights through chat-style components, prompt-based summaries, and snapshot-style views.

**Success Criteria**
- An **AI insights / chat interface** is integrated into the frontend
- Prompt configurations support AI-generated responses for the targeted dashboard context
- AI insight snapshots display relevant metrics and summaries in the UI
- AI-assisted recommendations or explanations can be surfaced alongside dashboard insights

---

### 3. Expand and Polish Targeted Analytics Cards
Strengthen Sprint 3 analytics coverage by adding or refining selected cards and metrics, especially around course completion and physical logging data.

**Success Criteria**
- The **Course Completion Card** is functional end-to-end and placed correctly on the dashboard
- Water intake is supported as a first-class physical metric in aggregate and distribution views
- Existing cards render with corrected formatting, units, and page placement
- Updated metrics integrate cleanly into both overview cards and detailed insight views

---

### 4. Establish CI/CD and Cloud Hosting Foundations
Introduce deployment and workflow automation so the system is easier to validate, ship, and host in a consistent environment.

**Success Criteria**
- A working **CI/CD workflow** is configured for the project repository
- Core workflow steps support automated build and/or deployment checks
- The application can be hosted on a **Google Cloud VM** environment
- Deployment setup improves team confidence in integration and release readiness

---

### 5. Improve Maintainability, Reliability, and Integration Stability
Refactor backend view logic, clean up integration issues introduced by rapid feature expansion, and strengthen testing for new Sprint 4 functionality.

**Success Criteria**
- Major backend view logic is reorganized into clearer modular files
- Recently added dashboard and insight features are supported by targeted unit tests
- Import, URL, formatting, rendering, and deployment integration issues are resolved
- No critical bugs prevent use of the View Insights layer, AI insight flow, new cards, or hosted workflow

---

## Metrics for Measurement
The release will be evaluated using:
- Successful rendering and interaction of the **View Insights** popup/layer
- Correct data returned by new insight trend and distribution endpoints
- Working AI chat / insight snapshot integration in the frontend
- Successful placement and rendering of the **Course Completion Card**
- Correct aggregation and display of **water intake** metrics
- Working repository **CI/CD workflow** and deployment-related configuration
- Successful hosted setup on a **Google Cloud VM**
- Expanded unit test coverage for new backend and card logic
- No critical bugs affecting insight navigation, chart formatting, API integration, or deployment flow

---

# 2. Release Scope

Sprint 4 expands the product from a complete analytics dashboard into a more interactive insight exploration experience. The sprint adds drill-down capability, AI-supported interpretation, selected card improvements, hosted deployment infrastructure, and a substantial round of backend refactoring and bug-fix stabilization.

## Included Features

### View Insights Layer
A new detailed-insight experience was introduced so users can inspect metrics beyond the default dashboard cards.
- **View insights layer v1 / v2** implementation
- **View insights popup** flow for opening detailed analytics
- Backend support for **aggregate insight distribution** endpoints
- Backend support for **aggregate insight trend** endpoints
- Improved layout logic for insight rendering based on metric type
- Enhanced chart flexibility through **y-axis formatting** and **unit support**

---

### AI Insights / Recommender Experience
Sprint 4 adds an AI-supported interaction layer that helps users interpret analytics more actively.
- Rudimentary **AI Insights** feature with backend service and frontend integration
- **Prompt configuration** enhancements to support AI responses
- **Chat components** for user interaction with insights
- **AI chat functionality** integrated with chat input and insights panel behavior
- **AI snapshot** enhancements with additional metrics and UI updates
- Foundations for an **AI recommender / explainer page** tied to dashboard insight consumption

---

### Course Completion Card Expansion
Course analytics were extended with a new completion-focused summary card and related fixes.
- Added backend support for the **Course Completion Card**
- Added frontend/dev-page work to validate card behavior and placement
- Placed the **Course Completion Card** onto the target page
- Fixed broken **CourseCompletionCardView** behavior
- Cleaned up supporting test page and card integration flow
- Added **unit tests** for the new course completion card logic

---

### Physical Metrics Expansion: Water Intake
Physical analytics were refined by improving support for water as a tracked organizational wellness metric.
- Added **WaterIntakeLog** model
- Populated analytics data for water intake in mock/sample data
- Integrated water intake into **PhysicalDistributionView**
- Added **water aggregate stat** support
- Updated physical aggregate logic to use **water intake** in place of calorie-oriented display where appropriate
- Added **water-related unit tests** and corrected API response formatting

---

### CI/CD and Cloud Hosting Enablement
Sprint 4 also added foundational deployment infrastructure so the project can move closer to a hosted, release-ready workflow.
- Added **CI/CD workflow configuration** to automate parts of the integration and delivery process
- Introduced deployment-oriented workflow files for more consistent team integration
- Set up hosting support using a **Google Cloud virtual machine (VM)**
- Improved release readiness by connecting development changes more directly to a deployable environment
- Extended Sprint 4 beyond feature delivery into a more complete engineering and deployment milestone

---

### Backend Refactoring and View Modularization
A substantial backend cleanup was completed to support the expanding dashboard and insight layer.
- Refactored `views.py` for improved readability and maintainability
- Moved major classes from `views.py` into separate view files
- Reworked date handling and aggregation logic for course completion proportions
- Improved organization of analytics view code for ongoing feature growth
- Resolved merge conflicts and reverted an unstable merge where necessary before reintegrating the safer version

---

### UI / Charting Improvements
Several frontend improvements were made to support the new drill-down and AI-assisted experience.
- Better **y-axis formatting** and label handling for line-chart cards
- Added explicit **unit support** to charts
- Adjusted insights layout dynamically based on **metric key**
- Continued modal/popup refactoring to support the insight layer flow
- UI updates for AI insight cards and snapshots

---

### Data Realism and Privacy-Oriented Mocking
Sprint 4 also included continued improvements to mock/sample data behavior.
- Enhanced activity and mood logging logic with **periodic dip days**
- Added more varied population of data for analytics testing
- Continued use of mock/sample data to simulate realistic dashboard behavior while preserving the anonymized organizational reporting focus

---

### Testing and Quality Assurance
Testing was expanded for the newly added Sprint 4 features.
- Added **unit tests** for the Course Completion Card
- Added **water aggregate** unit tests
- Fixed API formatting issues discovered during testing
- Used test-driven fixes to stabilize new insight endpoints and supporting views

---

## Excluded Features
- Role-based permission levels beyond the current authenticated dashboard model
- Production deployment and production data rollout
- Finalized production-grade AI recommendation logic or model evaluation framework
- End-user personalization features outside the organizational/admin insight workflow
- Advanced predictive analytics beyond the current aggregate insight and AI-assisted explanation scope

---

## Bug Fixes
- Fixed broken imports in refactored view modules
- Fixed URL formatting/comma issue affecting endpoint behavior
- Fixed broken **CourseCompletionCardView** implementation
- Corrected aggregate API formatting for water-related metrics
- Resolved integration problems caused by refactoring and feature branch merges
- Addressed overlapping trend / layout issues through view and composition updates
- Fixed workflow- and integration-level issues that affected deployment readiness

---

## Non-Functional Requirements
- **Maintainability:** Backend analytics logic should remain modular and readable as the number of insight endpoints grows
- **Reliability:** New drill-down views, chart formatting, AI insight integrations, and deployment workflows must function without blocking errors
- **Usability:** The View Insights flow should make it easier for users to inspect analytics in context rather than relying only on dashboard summary cards
- **Extensibility:** Prompt configurations, chat components, modularized view files, and CI/CD setup should support future AI and analytics expansion
- **Consistency:** New cards, insight layers, and hosted environments should follow the existing dashboard’s expected behavior and configuration patterns

---

# 3. Dependencies and Limitations

## Frontend
- React framework
- Chart visualization libraries
- Modal / popup UI components
- Dashboard card and line-chart infrastructure
- AI chat / insights panel components

## Backend
- Django framework
- TimescaleDB / PostgreSQL analytical storage
- Aggregate analytics endpoints and view-specific query infrastructure
- Mock/sample data population utilities

## Deployment / DevOps
- Repository workflow automation for **CI/CD**
- Hosted environment on **Google Cloud VM**
- Deployment configuration supporting more consistent integration and release flow

## Quality Assurance
- Unit testing for card views, aggregate metrics, and supporting analytics endpoints
- Integration checks for frontend/backend dashboard and insight-layer communication

---

## Limitations
- The system still relies on **mocked or generated data** rather than real organizational production data
- The AI insight layer is still **early-stage** and should be treated as assistive rather than authoritative analysis
- Some Sprint 4 functionality depends on the stability of refactored view infrastructure, recently added endpoints, and new deployment configuration
- Insight depth varies by metric, so not every dashboard card may yet have the same level of drill-down support
- Recommendation-style behavior remains foundational and is not yet a fully validated decision-support system
- Hosting and CI/CD foundations improve release readiness, but they do not yet represent a fully mature production DevOps pipeline

---

# 4. Deliverable Outcome

By the end of Sprint 4, the system demonstrates:
- A working **View Insights** drill-down experience for deeper metric exploration
- A first integrated **AI insights / recommender-style interface** for interpreting dashboard data
- Expanded and stabilized **course completion** and **water intake** analytics
- Improved **chart formatting, metric-specific layouts, and popup-based interaction flows**
- Stronger **backend modularity, testing coverage, integration stability, and deployment readiness**
- Early **CI/CD and Google Cloud VM hosting foundations** for a more deployable release process

This release moves the product from a completed organizational analytics dashboard toward a more interactive and assistive insight platform, where users can not only view company-level wellness metrics but also explore them in detail, receive AI-supported guidance on what those patterns may indicate, and benefit from a stronger engineering path toward hosted deployment.
