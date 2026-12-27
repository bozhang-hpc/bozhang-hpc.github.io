---
title: 'HPC Conferences'
summary: Paper deadlines, dates and places of the main HPC conferences
date: 2026-12-27
type: landing

design:
  spacing: '5rem'

# The dates come from data/conferences.json. scripts/conferences.py updates them every night and has the
# list of conferences. To add or drop one, see README.md.
sections:
  - block: conferences # layouts/_partials/hbx/blocks/conferences/block.html
    id: conferences
    content:
      title: HPC Conferences
      note: Most deadlines are “anywhere on Earth”. They can change, so please check the conference’s website (click its name).
      # By hand, for what the nightly update doesn't know. Without `rounds`, an entry is only used until the
      # update finds the conference. With `rounds`, it replaces what the update found, for a correction.
      # Example: rounds: [{paper: '2027-02-12', abstract: '2027-02-05'}]
      extra:
        - name: Euro-Par
          full: International European Conference on Parallel and Distributed Computing
          ccf: B
          year: 2027
          url: 'https://2027.euro-par.org/'
          start: '2027-08-23'
          end: '2027-08-27'
          place: Groningen, Netherlands
        - name: ICPP
          full: International Conference on Parallel Processing
          ccf: B
          year: 2027
          url: 'https://icpp2027.github.io/'
          start: '2027-09-13'
          end: '2027-09-17'
          place: Sapporo, Japan
        - name: Cluster
          full: IEEE International Conference on Cluster Computing
          ccf: B
          year: 2027
          url: 'https://clustercomp.org/2027/'
          start: '2027-09-21'
          end: '2027-09-24'
          place: Rennes, France
---
