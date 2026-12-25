---
title: 'Projects'
date: 2023-10-24
type: landing

# Project pages have only a short description, so hide their "1 min read" line
cascade:
  params:
    reading_time: false
    # No "Backlinks" box, which would list the other project pages that link to this one
    backlinks: false

sections:
  - block: portfolio
    id: projects
    content:
      title: Projects
      filters:
        folders:
          - projects
      # Newest first (by `date`), the same order as the old site
    design:
      columns: 3
---
