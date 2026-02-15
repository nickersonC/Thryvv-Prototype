# Thryvv Company Dashboard/ Apollo Nuggets

## Iteration 01 - Review & Retrospect

* **When:** 15th February 2026, 5:00 PM
* **Where:** Online via Zoom

## Process - Reflection

In this sprint, we were able to implement the full frontend that is identical to the mock-up that we had in Sprint 0. Included with it are three main features that illustrate how the dashboard product will function, which are the features we set out at the beginning of the Sprint. In the demo meeting, we were able to demonstrate the overview page of our website and its card components smoothly with no bugs, allowing us to receive good impressions from the TA. To which we will keep the same standard in upcoming sprints.

#### Decisions that turned out well

List process-related (i.e. team organization) decisions that, in retrospect, turned out to be successful.

1. **The decision to focus on demonstrable frontend along with backend**, not just implementing the backend functionalities, as it allowed us to effectively communicate and showcase the sprint’s features in the demo meeting.
2. **Work was decently distributed** that all members were able to finish on time, and easily integrate all the features together before the demo meeting.
3. **The daily stand ups** kept everyone on track and encouraged members to create personal work timelines and ensured members were aware of other’s progress.

#### Decisions that did not turn out as well as we hoped

List process-related (i.e. team organization) decisions that, in retrospect, were not as successful as you thought they would be.

* **Timing Challenges:** Sprint 1 started less than two weeks before the deadline. As the week before the deadline was highly concentrated in assignment deadlines and midterms from all courses, it posed a challenge for lots of our members to manage time.
* **Initial Communication:** Communication on expected outputs and feature integration was initially lacking, as there was some lack of clarity on the scope of each implementation assigned.

#### Planned changes

List any process-related changes you are planning to make (if there are any)

* **Architecture Shift:** Changing from a decentralized data fetching logic to a main controller unit to pass on to all card components rather than individual components handling their own fetching. This makes the controller and the components more modular.
* **Timeline Expansion:** Expand the sprint timeframe to space out more time between standup meetings; this will allow for more meaningful updates with substantial progress.

## Product - Review

#### Goals and/or tasks that were met/completed:

* Development of the database structure and architecture, including the mock data
* Development of the complete frontend rendering + css template
* Implementation of aggregate statistics card component on both backend and frontend
* Implementation of donut chart card component on both backend and frontend
* Development of the granular time slicer’s frontend

#### Goals and/or tasks that were planned but not met/completed:

* Lack of dynamic card component interaction with time slicing variables, as we haven’t gotten to implementing it yet

## Meeting Highlights

Going into the next iteration, our main insights are:

* We will aim to have a short meeting with the client to make sure the direction of the software we’re working on aligns with their initial vision.
* Refactoring the existing and to be added card components’ data fetching logic to a centralized unit.
* Implementation of dynamic data passing (time sliced) will accelerate our implementation greatly, and the last steps will be to put the cards into boards and code the data analytics.