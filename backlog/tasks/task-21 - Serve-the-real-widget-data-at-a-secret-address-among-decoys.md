---
id: TASK-21
title: Serve the real widget data at a secret address among decoys
status: In Progress
assignee: []
created_date: '2027-01-02 06:57'
updated_date: '2027-01-02 06:57'
labels: []
dependencies: []
ordinal: 21000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Arnab asked on 2027-01-02 for the real data to sit at a random address, with similar addresses serving believable made-up data, because the widget cannot send a password.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Only the address named by WIDGET_SECRET_NAME serves real data
- [x] #2 Every other /api/ address serves believable, steady made-up data
- [x] #3 Nothing is served when the secret is missing or short
- [ ] #4 GitHub no longer publishes steps and runs to the widget-data branch
- [ ] #5 The widget on the iPhone reads the secret address
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Replaces the public /api/widget in TASK-19 and TASK-20.
<!-- SECTION:NOTES:END -->
