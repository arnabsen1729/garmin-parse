---
id: TASK-18
title: Publish steps and runs for an iOS widget
status: In Progress
assignee: []
created_date: '2027-01-01 14:46'
labels: []
dependencies: []
ordinal: 18000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
An iOS widget needs daily steps and monthly run volume. The existing sync only fetches activities through the unofficial login, so this uses Garmin's official Personal API instead.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A command writes the last 7 days of steps and runs since last month as JSON
- [ ] #2 An hourly workflow publishes that JSON to the widget-data branch without keeping history
- [ ] #3 README documents key setup and that step counts become public
- [ ] #4 A live run with a real Garmin key succeeds
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Add widget-summary command on the official client, an hourly workflow, tests and README section.
<!-- SECTION:PLAN:END -->
