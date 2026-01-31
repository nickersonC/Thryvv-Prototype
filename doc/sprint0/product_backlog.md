# Product Backlog

## Table of Contents

1. [Physical Health User Stories](#physical-health-user-stories)
   1. [Physical Health Activity Insights](#physical-health-activity-insights)
2. [Mental Health User Stories](#mental-health-user-stories)
   1. [Mood Participation and Sentiment](#mood-participation-and-sentiment)
3. [Habit Engagement User Stories](#habit-engagement-user-stories)
   1. [Habit Engagement and Completion Patterns](#habit-engagement-and-completion-patterns)
4. [Engagement Analytics User Stories](#engagement-analytics-user-stories)
   1. [Proving Platform Value (Adoption)](#proving-platform-value-adoption)
   2. [Identifying Root Causes of Stress (Topic Interest)](#identifying-root-causes-of-stress-topic-interest)
   3. [Monitoring Company Morale (Sentiment)](#monitoring-company-morale-sentiment)
   4. [Optimizing Event Spend (ROI)](#optimizing-event-spend-roi)
5. [MyCourses User Stories](#mycourses-user-stories)
   1. [Enrollment and Completion Overview](#enrollment-and-completion-overview)
   2. [Course Performance Rankings](#course-performance-rankings)
   3. [Instructor and Category Filters](#instructor-and-category-filters)
6. [Tracker User Stories](#tracker-user-stories)
   1. [Wellbeing Score Trends](#wellbeing-score-trends)
   2. [Daily Notes Keyword Analysis](#daily-notes-keyword-analysis)
   3. [Tracker Adoption Rate](#tracker-adoption-rate)
   4. [Check-In Participation Counts](#check-in-participation-counts)
   5. [Most Used and Completed Activities](#most-used-and-completed-activities)
   6. [Yearly Wellbeing Low Points](#yearly-wellbeing-low-points)
   7. [Most Appealing Product Types](#most-appealing-product-types)
   8. [Highest Engagement Community Post Types](#highest-engagement-community-post-types)
   9. [Most Prevalent AI Chat Topics](#most-prevalent-ai-chat-topics)
7. [Appointments User Stories](#appointments-user-stories)
   1. [Scheduled and Completed Appointment Totals](#scheduled-and-completed-appointment-totals)
   2. [Appointment Type Filtering](#appointment-type-filtering)
8. [AI Chat User Stories](#ai-chat-user-stories)
   1. [AI Chatbot Usage Volume](#ai-chatbot-usage-volume)
   2. [AI Chatbot Theme Filtering](#ai-chatbot-theme-filtering)
   3. [Engagement and Results Monitoring](#engagement-and-results-monitoring)
   4. [Yearly Activity and Attitude Analysis](#yearly-activity-and-attitude-analysis)

---

## Physical Health User Stories

### Physical Health Activity Insights

**User Story**
As a dashboard viewer, I want to see aggregated physical health activity trends and summaries so that I can understand engagement levels and overall movement patterns over time to inform program effectiveness and participation decisions.

**Acceptance Criteria**

1. Given the dashboard is loaded and a time range is selected, when step activity exists for at least 20 users, then a line chart shows total steps per Day/Week/Month/Year bucket.
2. Given fewer than 20 users have logged steps in the selected period, when the steps chart attempts to render, then the chart is hidden and a "Not enough data available" message is shown.
3. Given no step activity exists, when the dashboard loads, then an empty state with "No activity data for selected period" is displayed.
4. Given at least 20 users logged steps, when the total steps KPI renders, then total steps for the selected period are displayed.
5. Given fewer than 20 users logged steps, when the total steps KPI renders, then the KPI is hidden.
6. Given step data exists for at least 20 users, when the average steps per user KPI renders, then average steps per active user are displayed.
7. Given at least 20 enrolled users, when step activity exists, then the percentage of users who logged steps is displayed.
8. Given calorie data exists for at least 20 users, when the average calories burned KPI loads, then average calories burned per active user are displayed.
9. Given at least 20 users logged steps, when the distribution chart renders, then users are grouped into predefined step buckets.
10. Given any step bucket contains fewer than 5 users, when the distribution is displayed, then that bucket is suppressed.
11. Given BPM data exists for at least 20 users, when the trend chart loads, then the average BPM per time bucket is displayed.
12. Given fewer than 20 users have BPM data, when the BPM chart renders, then the chart is hidden.

---

## Mental Health User Stories

### Mood Participation and Sentiment

**User Story**
As a dashboard viewer, I want to see aggregated mood participation and sentiment metrics so that I can monitor emotional engagement trends and overall wellbeing signals across the organization.

**Acceptance Criteria**

1. Given at least 20 enrolled users exist, when mood check-ins occur, then a trend line displays the percentage of users submitting mood entries per Day/Week/Month/Year bucket.
2. Given fewer than 20 enrolled users, when the mood trend attempts to render, then the chart is hidden and a suppression message is shown.
3. Given at least 20 mood entries exist in the selected period, when KPI metrics load, then the median mood score and mean mood score are displayed.
4. Given fewer than 20 mood entries exist, when the mood KPIs render, then both KPIs are hidden.
5. Given at least 20 mood responses exist, when the distribution chart loads, then mood scores are grouped into predefined score buckets.
6. Given any mood bucket contains fewer than 5 responses, when the distribution is displayed, then that bucket is suppressed.
7. Given fewer than 20 total mood responses exist, when the distribution chart renders, then the chart is hidden.
8. Given any mood distribution is shown, when values are displayed, then only aggregated counts are visible and no individual responses are exposed.

---

## Habit Engagement User Stories

### Habit Engagement and Completion Patterns

**User Story**
As a dashboard viewer, I want to see aggregated habit engagement, completion patterns, and checklist performance so that I can identify participation levels, friction points, and the most impactful goals across the cohort.

**Acceptance Criteria**

1. Given at least 20 enrolled users exist, when habit check-ins occur, then a trend line shows the percentage of users interacting with habits per Day/Week/Month/Year bucket.
2. Given fewer than 20 enrolled users, when the habit trend renders, then the chart is hidden.
3. Given at least 20 users have assigned habits, when checklist completion is calculated, then the average checklist completion percentage is displayed.
4. Given fewer than 20 qualifying users, when the checklist completion KPI renders, then the KPI is hidden.
5. Given at least 20 users exist, when checklist completion is evaluated, then users are grouped into predefined completion-percentage buckets.
6. Given any completion bucket contains fewer than 5 users, when the distribution is displayed, then that bucket is suppressed.
7. Given fewer than 20 users overall, when the completion distribution renders, then the chart is hidden.
8. Given any completion distribution is shown, when values are displayed, then only aggregated bucket counts are visible.
9. Given at least 20 users complete checklist items, when goals are ranked, then checklist goals are ordered by highest completion count.
10. Given at least 20 users have assigned habits, when completion rates are calculated, then checklist items are ranked by lowest completion percentage.
11. Given fewer than 20 qualifying users for either ranking, when rankings render, then the affected ranked list is hidden.
12. Given rankings are displayed, when values are shown, then only aggregated counts or percentages are visible with no individual-level data.

---

## Engagement Analytics User Stories

### Proving Platform Value (Adoption)

**User Story**
As Alex (HR Director), I want to view the Active Community Ratio alongside the User Contribution Frequency on my dashboard so that I can differentiate between passive users who just book appointments and active users who are building a company culture, proving the platform's long-term value.

**Acceptance Criteria**

1. Given Alex is logged into the analytics dashboard, when she navigates to the Overview tab, then she sees the Active Community Ratio displayed as a percentage calculated by Unique Community Visits divided by Total Active Users.
2. Given Alex is viewing the engagement metrics, when she looks at the activity section, then she sees a trend graph displaying User Contribution Frequency (number of posts per month) over the last quarter.

### Identifying Root Causes of Stress (Topic Interest)

**User Story**
As Alex (HR Director), I want to see a Topic Interest heatmap comparing clicks on categories like Mental Health vs. Exercise so that I can allocate our external budget correctly based on what employees are actually seeking.

**Acceptance Criteria**

1. Given the dashboard has gathered click data, when Alex accesses the Topic Interest section, then she sees a visual heatmap or pie chart showing the percentage breakdown of clicks for each category (e.g., Mental Health, Exercise).
2. Given the heatmap is displayed, when Alex clicks on the Mental Health segment, then the view drills down to show the trend of interest in that category over time.

### Monitoring Company Morale (Sentiment)

**User Story**
As Gabriel (HR Associate), I want to see a Sentiment Score and a list of Trending Keywords extracted from community posts so that I can detect negative vibes or specific anxieties (e.g., "Sleep," "Deadlines") early and organize a relevant intervention before burnout spreads.

**Acceptance Criteria**

1. Given the NLP engine has processed recent comments, when Gabriel loads the Community Health page, then he sees an overall Vibe Check score categorized as Positive, Neutral, or Negative.
2. Given there is active discussion in the community, when Gabriel views the "What's on their mind" widget, then he sees the top 5 trending keywords extracted from post titles and comments for the current week.

### Optimizing Event Spend (ROI)

**User Story**
As Gabriel (HR Associate), I want to track the Interest-to-Action Rate and Event Retention for hosted workshops so that I can stop spending budget on events that get high views but low RSVPs and focus on the ones that actually drive repeat attendance.

**Acceptance Criteria**

1. Given a workshop event has been published, when Gabriel views the event report, then he sees a comparison view displaying the number of Event Impressions versus the number of actual RSVPs (Interest-to-Action Rate).
2. Given Gabriel is analyzing long-term engagement, when he views the retention metrics, then he sees a count of users who have attended more than one event in the last 3 months.

---

## MyCourses User Stories

### Enrollment and Completion Overview

**User Story**
As a platform admin, I want to access a comprehensive overview of enrollment and completion metrics for courses and lessons so that I can understand how users engage with the platform and view trends.

**Acceptance Criteria**

1. Given I am a platform admin on the analytics dashboard, when I open the Overview section, then I see total enrollments, total completions, and averages per user (courses enrolled, courses completed, lessons completed) displayed in a single consolidated view.

### Course Performance Rankings

**User Story**
As a platform admin, I want to view popularity rankings, completion rates, and average completion times for courses so that I can evaluate which content performs well and where improvements are needed.

**Acceptance Criteria**

1. Given I am on the course performance analytics section, when the metrics load, then I see a ranked list of courses by popularity along with their completion rates and average completion times.

### Instructor and Category Filters

**User Story**
As a platform admin, I want to filter analytics by instructor and category so that I can compare specific segments against overall performance and gain more targeted insights.

**Acceptance Criteria**

1. Given I am viewing the analytics dashboard, when I apply an instructor or category filter, then the dashboard updates to display only the metrics relevant to the selected instructor or category.

---

## Tracker User Stories

### Wellbeing Score Trends

**User Story**
As a platform admin, I want to view average energy, sleep, mood, and wellness scores over different time periods so that I can understand overall user wellbeing trends across the platform.

**Acceptance Criteria**

1. Given I am on the platform analytics dashboard, when I select a time range (hourly, daily, weekly), then the dashboard displays graphs showing average energy, sleep, mood, and overall wellness scores for that period.

### Daily Notes Keyword Analysis

**User Story**
As a platform admin, I want to see an analysis of commonly used keywords from users' daily notes so that I can identify patterns and themes related to user wellbeing.

**Acceptance Criteria**

1. Given I am viewing the tracker insights section, when keyword analysis is generated, then a word cloud is displayed showing the most frequently used terms associated with user logs.

### Tracker Adoption Rate

**User Story**
As a platform admin, I want to view the percentage of users actively logging with the tracker so that I can monitor adoption and engagement of the tracking feature.

**Acceptance Criteria**

1. Given I am on the tracker usage analytics page, when the system loads usage data, then I see the percentage of users who submitted at least one tracker entry in the selected time period.

### Check-In Participation Counts

**User Story**
As a dashboard viewer, I want to see how many users completed check-ins in each time period so that I can understand participation rates when they increase or decrease.

**Acceptance Criteria**

1. Given I have access to the dashboard, when I select a time period, then I see the number of users who completed check-ins during that period.
2. Given check-in data exists, when I change the selected time range, then I see the participation metrics update accordingly.
3. Given no check-ins occurred in a selected period, when I view the dashboard, then I see zero completions displayed without errors.

### Most Used and Completed Activities

**User Story**
As a dashboard viewer, I want to know which activity on Thryvv is the most used and completed so that I can appropriately endorse and develop those areas.

**Acceptance Criteria**

1. Given activity data exists, when I view the activity analytics section, then I see activities with their usage and completion counts.
2. Given multiple activities exist, when I sort activities by usage or completion rate, then I see the most used and completed activity at the top.

### Yearly Wellbeing Low Points

**User Story**
As a dashboard viewer, I want to know when employees are worst off mentally and physically so that I can provide support without needing to personally ask and survey.

**Acceptance Criteria**

1. Given anonymized wellbeing data exists over time, when I view yearly trends, then I see aggregated mental and physical wellbeing scores by time period.

### Most Appealing Product Types

**User Story**
As a dashboard viewer, I want to know which product types are most appealing to users so that I can better select products for giveaways, incentives, or selling.

**Acceptance Criteria**

1. Given product interaction data exists, when I view product analytics, then I see product types with their engagement metrics.
2. Given product interaction data exists, when I sort product types by engagement, then I see the most appealing product types first.

### Highest Engagement Community Post Types

**User Story**
As a dashboard viewer, I want to know which community post types have higher engagement so that I can produce more appealing content and events for users and employees.

**Acceptance Criteria**

1. Given posts have types, when total engagement is calculated, then I can see which content types have the most and least engagement.

### Most Prevalent AI Chat Topics

**User Story**
As a dashboard viewer, I want to know which AI chat topics are most prevalent so that I can better understand what employees need help with.

**Acceptance Criteria**

1. Given there is memory data on AI chatbots, when I view chatbot topics, then I can see the most frequently discussed topics.

---

## Appointments User Stories

### Scheduled and Completed Appointment Totals

**User Story**
As a platform admin, I want to view the collective number of scheduled and completed appointments in a time range within the organization so that I can see if people are scheduling appointments and completing their appointments.

**Acceptance Criteria**

1. Given appointment scheduling data exists, when I view the appointments section and select a time range, then I see the number of appointments scheduled in that time range.
2. Given appointment scheduling and completion data exists, when I view the appointments section and select a time range, then I see the number of appointments completed and a percentage showing completed appointments out of total scheduled appointments within that time range.

### Appointment Type Filtering

**User Story**
As a platform admin, I want to filter my dashboard's view to only show scheduled and completed appointments of a certain type in a time range so that I can see specifically what type of appointments are being scheduled and fulfilled.

**Acceptance Criteria**

1. Given appointment scheduling data exists, when I view the appointments section, select a time range, and select a filter based on type of appointment, then the dashboard updates to show scheduled appointments relevant to the selected filter category within that time range.
2. Given appointment scheduling and completion data exists, when I view the appointments section, select a time range, and select a filter based on type of appointment, then the dashboard updates to show scheduled appointments, completed appointments, and a completion percentage for the selected filter category within that time range.

---

## AI Chat User Stories

### AI Chatbot Usage Volume

**User Story**
As a platform admin, I want to see how often people in the organization are using the AI chatbot so that I know if there is an overall need for assistance within the organization.

**Acceptance Criteria**

1. Given AI chatbot data exists, when I view the AI chatbot section and select a time range, then the number of times the AI chatbot was used within that time range is displayed.

### AI Chatbot Theme Filtering

**User Story**
As a platform admin, I want to filter by themes of what is being done with the AI chatbot so that the organization can focus on specific themes and adjust strategies accordingly.

**Acceptance Criteria**

1. Given AI chatbot data exists, when I view the AI chatbot section with a selected time range and select a theme, then the number of times the AI chatbot was used within that time range filtered by the selected theme is displayed.

### Engagement and Results Monitoring

**User Story**
As a company's stakeholder, I want to monitor and increase engagement and results from Thryvv so that I can make the most of the firm's investment in mental health development and support services.

**Acceptance Criteria**

1. Given there is substantial data on employee engagement, when I view the dashboard and review overall performance, then I can identify actions to increase Thryvv engagement and better incentivize employees to use the service.

### Yearly Activity and Attitude Analysis

**User Story**
As an HR manager, I want to analyze and learn from employees' activity and attitude throughout the work year so that I can better accommodate needs and struggles and produce strong HR performance results.

**Acceptance Criteria**

1. Given there is data on what employees like and benefit from and when they need support most, when I look at the overall mood of the company, then I can organize events, support, and educational sessions to match employee needs.
