---
title: 'Teaching'
date: 2026-12-21
type: landing

# Each course offering is a folder here with an index.md (see 2026-fall-cs5442/index.md).
# Course pages give their term in the title, so they hide the date, reading time and "Last
# updated" line (`date` is the first day of class), and also the share buttons, author box and
# the link to the next course page.
cascade:
  params:
    show_date: false
    reading_time: false
    show_date_updated: false
    share: false
    profile: false
    pager: false

sections:
  - block: collection
    id: teaching
    content:
      title: Teaching
      # All course pages in this folder, newest first by their `date` (the first day of class)
      count: 0
      filters:
        folders:
          - teaching
    design:
      # layouts/_partials/views/course.html
      view: course
---
