# Thryvv Company Dashboard/ Apollo Nuggets

## Iteration 04 - Review & Retrospect

* **When:** 5th April 2026, 7:00 PM
* **Where:** Online

## Process - Reflection

In this sprint, we focused on extending the dashboard into a more interactive insight experience while also making the project more deployment-ready. Beyond adding new product-facing functionality such as the View Insights layer and AI-assisted chat-style insight flow, we also had to make important process and ownership decisions around hosting, deployment, and what would happen if the client wanted to continue using the software after the course project ends.

This sprint helped us better understand not only the technical direction of the project, but also the boundaries of the client relationship. By discussing the client’s request for indefinite hosting and access to the code with the professor, we clarified that this is still a course project and that the client does not automatically own the codebase. That clarification gave us a better basis for decision-making moving forward and helped us think more carefully about deployment choices.

#### Decisions that turned out well

List process-related (i.e. team organization) decisions that, in retrospect, turned out to be successful.

1. **The decision to speak with the professor about code ownership and indefinite hosting expectations** turned out well because it clarified the boundaries of the client relationship. Since the project is still a course project, this discussion helped us better understand that the client does not automatically own the code, even if they are interested in continuing to use the software after the course.
2. **The decision to use Google Cloud for hosting and deployment** turned out well because it supports easier integration and migration. If the client later decides to purchase the code and continue hosting the software, Google Cloud provides a practical environment that can be transitioned more smoothly than a less flexible setup.

#### Decisions that did not turn out as well as we hoped

List process-related (i.e. team organization) decisions that, in retrospect, were not as successful as you thought they would be.

* **Delaying the refactor of `views.py` until later in the sprint** did not turn out well. Because so many branches were merging into the same large file, it caused significant merge conflicts and made integration much more chaotic than necessary. Refactoring this earlier would likely have reduced the number of merge issues and made the sprint smoother.

#### Planned changes

List any process-related changes you are planning to make (if there are any)

* None.

## Product - Review

#### Goals and/or tasks that were met/completed:

* Development of the **View Insights** layer and popup flow for more detailed insight exploration
* Implementation of the **AI insights/chat-style interface**, including chat input and insight panel integration
* Enhancement of AI insight snapshots and supporting prompt/configuration logic
* Development and placement of the **Course Completion Card**, along with related backend logic and fixes
* Addition of **water intake** support in physical analytics, including model, aggregation, and distribution integration
* Refactoring of `views.py` into more modular view files for better readability and maintainability
* Improvements to chart formatting, y-axis labeling, layout flexibility, and unit handling
* Setup of **CI/CD workflow** infrastructure
* Hosting and deployment setup using a **Google Cloud VM**
* Added unit tests and bug fixes for newly added Sprint 4 features
* Disucssing next steps and managing expectations with the client

#### Goals and/or tasks that were planned but not met/completed:

* None.

## Meeting Highlights

* The TA suggested eithe a TA or the professor joins us in the client proposal meeting for safety measures.
* We requested consideration for an extension as out team has to deal with contracting and financial considerations
