---
title: 'Experience'
date: 2023-10-24
type: landing

design:
  spacing: '5rem'

# Note: `username` refers to a file name in `data/authors/`

sections:
  - block: resume-experience
    id: experience
    content:
      username: bozhang
    design:
      # Hugo date format
      date_format: 'Jan 2006'
      # Education or Experience section first?
      is_education_first: false
      # Awards follow Education at the same distance as Education follows Experience
      spacing:
        padding: ['var(--hb-spacing-section)', '0', '4rem', '0']
  - block: award-list # layouts/_partials/hbx/blocks/award-list/block.html
    id: awards
    content:
      username: bozhang
      title: Awards
    design:
      spacing:
        padding: ['0', '0', 'var(--hb-spacing-section)', '0']
---
