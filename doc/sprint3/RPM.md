# Release Plan — Sprint 3

## Release Name
**Insight Expansion & Dashboard Completion Release**

---

# 1. Release Objectives (SMART)

This sprint builds on the authenticated dashboard and analytics foundation from Sprint 2 by completing the remaining major dashboard pages, expanding page-specific insight cards, improving terminology and usability, and strengthening reliability through testing and refactoring. The release focuses on turning the dashboard from a strong prototype into a more complete multi-page analytics experience with better privacy handling, clearer naming, and broader metric coverage.

## Primary Objectives

### 1. Complete Analytics Coverage Across Core Dashboard Pages
Expand the dashboard so each major page surfaces meaningful and actionable company-level insight through aggregate cards, trend charts, and proportion/distribution visualizations.

**Success Criteria**
- Sentiments Insights includes the planned aggregate cards, distributions, and wellness proportion views
- Community Insights includes aggregate cards, trend charts, total post metrics, and topical insight cards
- Physical Insights includes step, water, calorie, and BPM-related metrics and distributions
- Courses Management includes enrollment, completion, ranking, trend, and completion proportion analytics

---

### 2. Improve Dashboard Clarity and Usability
Refine naming, page structure, and filtering so the dashboard is easier to interpret and navigate.

**Success Criteria**
- All overview references to **mood** are updated to **wellness**
- The former **tracker** page is renamed to **physical** to better reflect its actual data content
- Course Management supports course area/topic filtering
- Cards are laid out consistently across pages with flexible, reusable components

---

### 3. Strengthen Data Accuracy, Privacy, and Reliability
Ensure analytics render correctly, use the right backend metrics, and respect privacy/anonymity requirements when data volumes are small.

**Success Criteria**
- Aggregate cards and charts fetch the correct metrics without missing data calls
- Previous-period calculations and metric units return accurate values
- Trend and proportion cards react correctly to time slicers
- Periods with fewer than 20 entries are hidden where required to preserve anonymity

---

### 4. Improve Maintainability Through Refactoring and Testing
Refactor shared dashboard infrastructure and expand test coverage so the new sprint features remain scalable and easier to maintain.

**Success Criteria**
- Widget/card infrastructure is refactored into a more modular registry/strategy-based system
- Widget identifiers are typed consistently
- Frontend and backend analytics changes are supported by additional unit and integration tests
- Styling, layout, and card flexibility improvements reduce repeated UI code and integration bugs

---

## Metrics for Measurement
The release will be evaluated using:
- Successful rendering of all newly added Sprint 3 cards and charts
- Correct data returned for sentiment, community, physical, and course analytics
- Working course area/topic filter functionality
- Accurate time-based updates for line charts, proportion cards, and aggregate metrics
- Expanded unit/integration test coverage for aggregate queries and related dashboard behavior
- No critical bugs affecting analytics accuracy, layout, or privacy handling

---

# 2. Release Scope

Sprint 3 expands the system from a partially complete analytics dashboard into a more comprehensive multi-page insight platform, with broader card coverage, stronger query reliability, improved naming consistency, and better frontend architecture.

## Included Features

### Sentiments Insights Expansion
Additional sentiment/wellness-related analytics were implemented from the dashboard foundations laid in previous sprints.
- **% of users who log tracker/wellness check-ins**
- **Average overall wellness**
- **Average energy**
- **Average sleep**
- **Energy level, sleep quality, and wellness metrics**
- **Distribution visualizations** for sleep, wellness, and energy
- **Positive / medium / negative wellness proportion cards**
- **Burnout risk card** integrated into the dashboard experience
- **Wellness proportion alerts** for high negative wellness spikes
- **Sentiment trend line charts** with improved data fetching and time-slicer support

---

### Community Insights Expansion
The community dashboard page was expanded to better reflect employee engagement and interaction patterns.
- **% of users who visit community pages**
- **% of users who comment/like**
- **% of users who post**
- **Total posts**
- **View / comment-like / post aggregate cards**
- **Topic interest snapshot**
- **Trending keywords**
- **Community trend line charts**
- **Company-filtered topic and keyword queries** so results reflect the correct organization

---

### Physical Insights Page Completion
The previous “tracker” terminology was clarified and the page was developed as a clearer **Physical Insights** page.
- **% of users who log steps**
- **Total steps**
- **Average steps**
- **Average water intake**
- **Distribution visualizations** for steps and BPM
- **Additional distributions** for water and calories
- **Physical aggregate queries** integrated into the shared dashboard structure

---

### Courses Management Expansion
Course analytics were extended to support engagement monitoring and completion analysis.
- **Course area/topic filter**
- **Course enrollment rate** (% of users who enroll)
- **Course completion rate out of enrolled users**
- **Average completion time per course**
- **Most popular course / course topic**
- **Trending courses**
- **Most/least enrolled courses ranking**
- **Most/least completed courses ranking**
- **Most unfinished courses ranking**
- **Course completion proportion buckets** for 0–33%, 33–66%, and 66–100%

---

### Dashboard Terminology and UX Improvements
Several naming and UX refinements were made to improve interpretability.
- All overview-page references to **mood** changed to **wellness**
- The **tracker** page renamed to **physical** to reduce confusion
- Flexible chart cards introduced to support varying content sizes and layouts
- Shared page skeleton/layout approach used so each page can consistently place finished cards

---

### Distribution Card and Layout Infrastructure
A reusable distribution card component and supporting layout work were implemented to support the new pages.
- New **distribution card component** added and modularized
- Layouts completed for the remaining dashboard pages
- View insights frontend simplified around reusable distribution-style visualizations

---

### Query, Data, and Integration Improvements
Backend and frontend analytics integration was expanded and corrected to support the new Sprint 3 dashboard cards.
- Added all **sentiment aggregate queries**
- Added all **community aggregate queries**
- Added **physical/tracker aggregate queries**
- Added **course management aggregate queries**
- Added and fixed **sentiment/community trends endpoints** and corresponding hooks
- Restored missing metric fetches where needed
- Added missing metrics such as **overall wellness** and **steps count** to aggregate views
- Fixed **aggregate previous time period calculation**
- Corrected **metric units**
- Improved custom tooltip labeling on proportion cards
- Enabled company-aware filtering for relevant queries

---

### Privacy and Anonymity Protections
Sprint 3 also improved privacy-conscious analytics behavior.
- Mood/wellness proportion charts now hide periods with fewer than 20 entries to reduce re-identification risk
- Cards and charts are designed to operate on aggregate company-level data rather than individual-level disclosure

---

### Refactoring, Styling, and Maintainability Improvements
Several engineering improvements were completed to make the dashboard easier to scale and maintain.
- Refactor to a **strategy/registry widget system**
- Added support for **typed widget IDs**
- Refactored chart and card styling for flexibility
- Reorganized style files into a dedicated styles structure
- Fixed responsive layout and hover-shadow issues
- Improved card insertion/layout handling across pages

---

### Testing and Quality Assurance
Testing was expanded to support the growing analytics surface area.
- Added more **unit tests** for aggregate queries
- Completed unit tests for the remaining aggregate query set
- Added/fixed **integration tests** for analytics behavior
- Included frontend unit testing work for recently added components and data paths
- Used testing to verify bug fixes in metrics, fetch flows, and chart rendering

---

## Excluded Features
- Role-based permission levels beyond the existing authenticated access model
- Production deployment and production data rollout
- Advanced predictive or prescriptive analytics
- Finalized educational/interpretive placeholder content explaining burnout concepts in detail

---

## Bug Fixes
- Fixed missing fetch calls affecting dashboard metrics
- Fixed previous-period aggregate calculations
- Corrected metric unit inconsistencies
- Corrected widget ID usage and typing issues
- Fixed post-refactor integration issues
- Fixed CSS/layout issues affecting responsiveness and visual consistency
- Corrected backend functionality for wellness/mood proportion behavior

---

## Non-Functional Requirements
- **Maintainability:** Modular widget registry/strategy architecture reduces duplication and improves extensibility
- **Reliability:** Aggregate queries, chart rendering, and time-based updates were stabilized through refactoring and testing
- **Usability:** Improved terminology, clearer page naming, and better card organization make the dashboard easier to understand
- **Privacy:** Small-sample suppression on selected charts helps preserve anonymity
- **Scalability:** The shared page skeleton, reusable cards, and aggregate query structure support continued dashboard growth

---

# 3. Dependencies and Limitations

## Frontend
- React framework
- Chart visualization libraries
- Reusable card/widget architecture

## Backend
- Django framework
- TimescaleDB / PostgreSQL analytical storage
- Aggregate analytics endpoints and supporting query infrastructure

## Quality Assurance
- Unit testing for aggregate queries and dashboard logic
- Integration testing for analytics-related functionality

---

## Limitations
- The system still relies on simulated or generated data rather than real company production datasets
- Some features build on foundations from prior sprints and remain dependent on earlier dashboard infrastructure
- Privacy suppression may hide results for sparse periods, reducing visibility in very small datasets
- Analytics remain exploratory and are not yet positioned as production-grade predictive insight
- Some explanatory/interpretive dashboard content remains placeholder-level rather than fully designed educational UX

---

# 4. Deliverable Outcome

By the end of Sprint 3, the system demonstrates:
- A more complete **multi-page analytics dashboard** spanning Sentiments, Community, Physical, and Courses Management
- Expanded **aggregate cards, line charts, distributions, rankings, and proportion views**
- Improved **terminology and usability**, especially around wellness vs. mood and physical vs. tracker naming
- Stronger **query reliability, privacy handling, and data accuracy**
- Better **frontend architecture, styling consistency, and test coverage**

This release moves the product beyond an authenticated analytics prototype toward a more complete and maintainable organizational insight dashboard, with broader analytical coverage, clearer UX, and stronger engineering foundations for future sprints.
