---
id: TASK-20
title: Add health metrics to the widget data
status: In Progress
assignee: []
created_date: '2027-01-02 06:49'
updated_date: '2027-01-02 10:20'
labels: []
dependencies: []
ordinal: 20000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The widget should also show resting heart rate, sleep, Body Battery, VO2 max and the last run's heart rate. Arnab chose to make them public at /api/widget on 2027-01-02.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 /api/widget includes the newest sleep, Body Battery and VO2 max, a week of resting heart rate and the last run's heart rate
- [x] #2 The widget-data branch does not contain them
- [ ] #3 The production address serves real values
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Extend the summary with an opt-in health part, and turn it on only in the Vercel function.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Field names were read from live answers (names and types only). 132 tests pass.

Arnab then asked for a secret address with decoys, so the real values are served there and not at /api/widget. See task-21.

After PR 6 merged, the secret address answered 502. The VO2 max call asked for 90 days, but only 28 had been tested live, so it now asks for 28, and one failed health call no longer fails the whole answer.

PR 7 did not fix the 502. The Vercel log Arnab shared showed a TypeError: one night in Garmin's sleep list has no date, which broke sorting. Undated records are now left out, and a test blanks every health field in turn.
<!-- SECTION:NOTES:END -->
