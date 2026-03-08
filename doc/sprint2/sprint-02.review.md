# Thryvv Company Dashboard/ Apollo Nuggets

## Iteration 02 - Review & Retrospect

* **When:** 8th March 2026, 5:45 PM
* **Where:** Online via Zoom

## Process - Reflection

In this sprint, we focused on refactoring the software infrastructure alongside wiring up some components with the new infrastructure to demonstrate that it works. Our goal was to make the codebase easily extendable and less coupable moving forward so when we eventually hand it off to the founders, it's easy to adapt and customize to their specific needs and wants. We also focused on implementing some actual features with this new infrastructure to demonstrate it works. 

Even though sprint 2 started less than two weeks before the deadline again despite initial desire, as all members had multiple midterm exams in the first week, we still had a better time managing the work on the second week, despite it being more than sprint 1.

#### Decisions that turned out well

List process-related (i.e. team organization) decisions that, in retrospect, turned out to be successful.

1. **The decision to contact and communicate with the client** We have been in touch with the founder of baremind holdings group and have been actively communicating and keeping them in the loop, receiving extra resources and thoughts from them as we go. This helps keep our product aligned and allows us to make the product more integrable into the company’s current infrastructure. Our next demo meeting will be in sprint 3.
2. **Database Migration** Taking the effort to match the existing infrastructure allows for easier future integration and extension. Using a columnar database with the timescaleDB extension on postgreSQL also enables faster loading time of the dashboard.

#### Decisions that did not turn out as well as we hoped

List process-related (i.e. team organization) decisions that, in retrospect, were not as successful as you thought they would be.

* **De-prioritizing Jira management** We had thought that we’d be able to retrospectively update Jira at the end of the sprint when we all reconvene and integrate. This on top of all our member’s lack of experience with Jira led us to have a poor reflection of our work tracking in the burndown chart.

#### Planned changes

List any process-related changes you are planning to make (if there are any)

* **More Active Project Management:** Improve project management by immediately managing the Jira backlog when the sprint starts, instead of handling the backlog after the sprint. Story points will be assigned at the start of the sprint, and tickets will be moved to “In Progress” as work begins to better reflect our true daily velocity. 
* **Timeline Expansion:** Sprint timeline should be expanded to space out time between standup meetings, which will allow for updates that show much more meaningful and substantial progress.

## Product - Review

#### Goals and/or tasks that were met/completed:

* Migration of the database structure and architecture to better reflect existing MVP, including revamped granular mock data
* Established synergy with the client.
* Development of trending keywords card, burnout risks card, and line chart card.
* Developed frontend structure and component data logic/hierarchy to allow for better extensibility, looser coupleability, and better meeting SOLID principles 
* Implementation of data querying for all components
* Development of summarised end points for quicker loading timed
* Development of the granular time slicer’s functionality
* Implementation of responsive design with hamburger navigation bar for smaller screens

#### Goals and/or tasks that were planned but not met/completed:

* Habit check-ins line on the line chart does not yet appear, the bug will be fixed in the next sprint
* Responsive design on the grid containing trending keywords and burnout risks cards is not yet implemented

## Meeting Highlights

* We will have a second demo and synergy meeting with the client
* Refactoring css styles 
* Complete the tasks mentioned in the previous section
