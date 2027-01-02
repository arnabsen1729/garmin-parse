---
id: TASK-19
title: Serve widget data live through Vercel
status: Done
assignee: []
created_date: '2027-01-02 04:59'
updated_date: '2027-01-02 06:49'
labels: []
dependencies: []
ordinal: 19000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
GitHub started only 2 of about 11 hourly scheduled runs, so the widget showed old numbers. The widget should get fresh Garmin data when it asks, with none needed from midnight to 7 AM India time.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 /api/widget returns the same JSON as the widget-summary command
- [x] #2 Answers are reused for a minute by day and until 7 AM after midnight
- [x] #3 A Garmin failure is not cached and does not expose details
- [x] #4 The production address serves real data with the key set in Vercel
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Share the fetch code with the CLI, add a Vercel Python function with cache headers and tests, then point the widget at it.
<!-- SECTION:PLAN:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added /api/widget on Vercel. Verified in production: real data, cache hit on the second request, query strings refused. Tests cover the cache times and failures.
<!-- SECTION:FINAL_SUMMARY:END -->
