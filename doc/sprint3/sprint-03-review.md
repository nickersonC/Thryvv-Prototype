# Thryvv Company Dashboard/ Apollo Nuggets

## Iteration 02 - Review & Retrospect

* **When:** 22nd March 2026, 1:00 PM
* **Where:** Online via Zoom

## Process - Reflection

In this sprint, we focused on turning the refactored dashboard structure into working product features across the major analytics pages. While Sprint 2 was centered more on infrastructure and proving that the new architecture could support future growth, Sprint 3 was about filling that structure in with real components, real queries, and more complete user facing insights. We also spent a significant amount of time on bug fixing, query cleanup, testing, and naming consistency so that the dashboard felt more cohesive as a product.

Sprint 3 started as soon as sprint 2 ended, resulting in a well divided and managed work flow. We also properly logged all activities on JIRA this time around. We had a loss in manpower this sprint due to personal reasons too but with proper communication and understanding, we were still able to pull through with the work and accommodate any needs from our team.

#### Decisions that turned out well

List process-related (i.e. team organization) decisions that, in retrospect, turned out to be successful.

1. **The decision to start early** We started earlier than every other sprints this time and it resulted in great workflow with good management
2. **Refactoring the frontend before fully scaling feature development** The widget refactor and page skeleton approach made it much easier to plug in new cards, line charts, and distributions across multiple pages without rewriting layout logic each time. This gave us a more reusable and extendable structure and helped different team members work on separate pages without constantly conflicting with one another.

#### Decisions that did not turn out as well as we hoped

List process-related (i.e. team organization) decisions that, in retrospect, were not as successful as you thought they would be.

* **Terminology and naming inconsistencies** Some naming choices created confusion during development, one part is around the use of "tracker" versus "physical" and "mood" versus "wellness" and one part is around variable and component naming in the code. Even though these were corrected, the changes created some avoidable rework across the frontend and documentation.

#### Planned changes

List any process-related changes you are planning to make (if there are any)

* **Consistent naming** We will lock down any new terms used in the UI, queries, and documentation, as they should be agreed on at the beginning of the sprint to reduce unnecessary renaming and cleanup later.

## Product - Review

#### Goals and/or tasks that were met/completed:

* Completed the major card implementations across all dashboard pages using the refactored widget-based frontend structure.
* Added distribution card component.
* Added privacy-aware handling by hiding periods with fewer than 20 entries in the wellness proportion chart.
* Renamed confusing terminology in the interface
* Expanded aggregate query support across the backend for Sentiments, Community, Physical, and Courses.
* Fixed several integration issues, including missing fetches, incorrect metric units, broken widget IDs, previous-period calculation bugs, and post-refactor issues.
* Added and expanded unit and integration testing for aggregate queries and related dashboard logic.

#### Goals and/or tasks that were planned but not met/completed:

* Adding water intake data and making it show in the dashboard
* Modifying and correcting the top completed and uncompleted courses card in the course management

## Meeting Highlights

* We will be presenting tomorrow on the thought process behind the product
* Next sprint will only focus on deliverables and bug fixes
* Complete the tasks mentioned in the previous section