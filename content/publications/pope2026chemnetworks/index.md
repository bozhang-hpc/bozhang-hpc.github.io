---
title: "ChemNetworks: New capabilities for high-throughput, real-time chemical graph construction and analysis"
authors:
  - "Daniel J. Pope"
  - Jackson Elowitt
  - bozhang
  - Manish Parashar
  - "Aurora E. Clark"
# Publication date (online, per Google Scholar)
date: "2026-06-09T00:00:00Z"
# Publication type, from the CSL standard (formatted as a YAML list)
publication_types: ['article-journal']
# Publication venue (structured)
publication:
  name: "Computer Physics Communications"
  volume: 327
  pages: "110252"
# Venue box and badges in publication lists (see layouts/_partials/views/citation.html)
# CPC is not on the CCF list; JCR Q1 (Physics, Mathematical) per m.ais.cn/journal/database/1988
venue_abbr: "CPC"
badges:
  - JCR Q1
# Only for search engines and link previews, which would show the asterisks of the abstract's italics
summary: >-
  A major revision of ChemNetworks for building and analyzing chemical graphs, with three-dimensional structure
  searches, in-memory data exchange with running simulations through DataSpaces, and a modular analysis framework.
# Published abstract (https://digitalcommons.mtu.edu/michigantech-p2/2719), without the program summary after it
abstract: |-
  A major revision of the ChemNetworks software (originally published in the *Journal of Computational Chemistry*, 2014, 35, 495–505) is presented. While the original ChemNetworks provided foundational graph construction capabilities for chemical systems, it was limited to simple distance and 3-body angular edge criteria, was not designed for high-performance computing environments or real-time operation alongside running simulations. This release addresses these limitations through three core contributions. First, a recursive Z-matrix-based search algorithm is introduced that enables chemically intuitive, arbitrarily descriptive three-dimensional structure searches, supporting geometric, energetic, and logical criteria. Second, the DataSpaces data staging framework is incorporated as an optional I/O engine, enabling in-memory data exchange between ChemNetworks and running simulations that eliminates persistent storage bottlenecks and supports real-time graph construction and analysis. Third, a modular analysis framework leveraging the igraph library is introduced, providing a straightforward plugin architecture for community-contributed workflows. Benchmark results demonstrate linear scaling with system size and efficient MPI parallelization across up to 64 cores, with total computational complexity of *O*(*NRT*/*P*), where *N* is the number of atoms, *R* is the Z-matrix depth, *T* is the number of timesteps, and *P* is the number of MPI processes.
featured: false

links:
  # Open-access copy in Michigan Tech's Digital Commons
  - type: pdf
    url: https://digitalcommons.mtu.edu/cgi/viewcontent.cgi?article=3779&context=michigantech-p2

# Standard identifiers for auto-linking
hugoblox:
  ids:
    doi: "10.1016/j.cpc.2026.110252"
---
