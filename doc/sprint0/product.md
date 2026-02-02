# Product Description: Thryvv Organisational Insight Layer

## Overview

Thryvv is a B2B2C wellness platform. Organisations are paying customers, while individuals are end users engaging with mental fitness content, prompts, programmes, and events. This project does not rebuild the core product. It prototypes a high-value organisational insight layer (sentiment report) that sits on top of existing engagement data and delivers anonymised, aggregated reporting for organisational decision-making.

## Target Users

- Organisational stakeholders (HR directors, HR associates, managers)
- Platform administrators (internal analytics users)

## Market Size Analysis

- Source: South Africa corporate wellness market outlook.
- Market projection: $576M in 2030, up from $464M in 2024 (CAGR ~3.7%).
- Market growth over 2024–2030: $576M minus $464M equals $112M total increase.
- Annualized increase (approximate): $112M divided by 6 years equals ~$18.7M per year.
- Capture assumption: If Thryvv captures 100% of the incremental market growth, that implies ~$17–19M in incremental annual revenue.
- More conservative range of 1 - 10% places annual revenue between 170K and 1.7M USD.
- Reference: `https://www.grandviewresearch.com/horizon/outlook/corporate-wellness-market/south-africa`

## Goals

- Provide anonymised, aggregated insights into wellness engagement and sentiment trends.
- Help organisations understand what content and interventions resonate most.
- Support decision-making without exposing individual-level data.

## Constraints and Non-Goals

- No individual-level reporting.
- No clinical diagnosis or monitoring.
- POPI-first privacy posture with anonymised, aggregated insights only.
- Focus on a prototype insight layer rather than core product rebuild.

## Assumptions

- Data is aggregated and only displayed when minimum thresholds are met (e.g., >=20 users, >=20 responses; buckets suppressed when <5 users/responses).
- Time-based views support Day/Week/Month/Year buckets where relevant.

## Scope

- Define an anonymised wellness engagement data model (frequency, completion, dominant themes, return behaviour).
- Prototype an internal dashboard that visualises engagement trends, content performance, and cohort patterns.
- Demonstrate decision support value via aggregated analytics and sentiment reporting.

## Prioritized Feature List

### P0 Core Insight Layer (Must Have)

1. **Anonymised engagement trends**
   - Trend lines for participation by time bucket (Day/Week/Month/Year) across key engagement data.
2. **Sentiment and mood insights**
   - Mood participation trends, median/mean mood KPIs, and anonymised distribution charts.
   - Vibe Check sentiment score (Positive/Neutral/Negative) from community content.
3. **Content and topic performance**
   - Topic Interest heatmap/pie chart by category with drill-down trend for selected topics.
   - Trending keywords list (top 5 weekly) from community posts/comments.
4. **Privacy guardrails in UI**
   - Threshold-based rendering (hide charts/KPIs below minimum participation).
   - Suppress low-count buckets to prevent re-identification.

### P1 Expanded Organisational Analytics (Should Have)

1. **Habit engagement and completion patterns**
   - Habit participation trends, average checklist completion KPI, distributions, and ranked goals/items.
2. **Physical health engagement summary**
   - Steps over time, total and average steps KPIs, calories burned, step distributions, BPM trends.
3. **Tracker engagement and wellbeing**
   - Average energy/sleep/mood/wellness trends.
   - Keyword analysis from daily notes (word cloud).
   - Tracker adoption rate (% of active loggers).
4. **Event ROI metrics**
   - Interest-to-Action Rate (impressions vs RSVPs).
   - Event Retention (repeat attendees in last 3 months).

### P2 Broader Platform Coverage (Nice to Have)

1. **Courses analytics**
   - Enrollment/completion overview, course performance rankings, instructor/category filters.
2. **Appointments analytics**
   - Scheduled/completed counts, completion percentages, appointment type filtering.
3. **AI chatbot analytics**
   - Usage volume and theme filtering; topic prevalence summaries.
4. **Additional engagement slices**
   - Check-in participation counts, most used/completed activities, wellbeing low points by time period.
   - Product type engagement rankings and community post type engagement summaries.

## Data Model (High-Level)

- **Engagement events**: timestamped, anonymised interactions by feature area (e.g., mood check-ins, habit check-ins, course progress, AI chat usage).
- **Aggregations**: user counts, completion percentages, averages, distributions, and trends by time bucket.
- **Themes and content types**: category tags for topic interest, keywords, and content format performance.

## Privacy and Anonymisation Considerations

- Minimum cohort thresholds before rendering metrics (e.g., >=20 users/responses).
- Suppression of buckets with low counts (e.g., <5) to protect anonymity.
- All reporting is aggregate-only; no individual-level data or identifiers displayed.

## Deliverables

- A lightweight dashboard prototype visualising the insight layer.
- Documentation of assumptions, data structures, privacy constraints, and technical limitations.
