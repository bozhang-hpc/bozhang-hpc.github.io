---
title: "Optimizing Data Movement for GPU-Based In-Situ Workflow Using GPUDirect RDMA"
authors:
- bozhang
- Philip E Davis
- Nicolas Morales
- Zhao Zhang
- Keita Teranishi
- Manish Parashar
# author_notes:
# - "Equal contribution"
# - "Equal contribution"
date: "2023-09-01T00:00:00Z"

# Schedule page publish date (NOT publication's date).
publishDate: "2023-08-24T00:00:00Z"

# Publication type.
# Accepts a single type but formatted as a YAML list (for Hugo requirements).
# Enter a publication type from the CSL standard.
publication_types: ['paper-conference']

# Publication venue (structured).
publication:
  name: "2023 29th International European Conference on Parallel and Distributed Computing"
  short_name: "Euro-Par 2023"

# Awards, honors, and recognitions (shown as badges).
awards:
  - name: "Best Paper Candidate"
    level: nominee
    issuer: "Euro-Par"

# Venue box and badges in publication lists (see layouts/_partials/views/citation.html)
venue_abbr: "Euro-Par'23"
badges:
  - CCF-B
abstract: The extreme-scale computing landscape is increasingly dominated by GPU-accelerated systems. At the same time, in-situ workflows that employ memory-to-memory inter-application data exchanges have emerged as an effective approach for leveraging these extreme-scale systems. In the case of GPUs, GPUDirect RDMA enables third-party devices, such as network interface cards, to access GPU memory directly and has been adopted for intra-application communications across GPUs. In this paper, we present an interoperable framework for GPU-based in-situ workflows that optimizes data movement using GPUDirect RDMA. Specifically, we analyze the characteristics of the possible data movement pathways between GPUs from an in-situ workflow perspective, and design a strategy that maximizes throughput. Furthermore, we implement this approach as an extension of the DataSpaces data staging service, and experimentally evaluate its performance and scalability on a current leadership GPU cluster. The performance results show that the proposed design reduces data-movement time by up to 53\% and 40\% for the sender and receiver, respectively, and maintains excellent scalability for up to 256 GPUs.

# Summary. An optional shortened abstract.
# summary: Lorem ipsum dolor sit amet, consectetur adipiscing elit. Duis posuere tellus ac convallis placerat. Proin tincidunt magna sed ex sollicitudin condimentum.

# tags:
# - Source Themes
featured: true



links:
  # Free full text on OSTI.gov, the U.S. Department of Energy's public archive
  - type: pdf
    url: https://www.osti.gov/servlets/purl/2000374
# url_pdf: http://arxiv.org/pdf/1512.04133v1
# url_code: 'https://github.com/wowchemy/wowchemy-hugo-themes'
# url_dataset: ''
# url_poster: ''
# url_project: ''
# url_slides: ''
# url_source: ''
# url_video: ''

# Featured image
# To use, add an image named `featured.jpg/png` to your page's folder. 
image:
  caption: ''
  focal_point: ""
  preview_only: false

# Associated Projects (optional).
#   Associate this publication with one or more of your projects.
#   Simply enter your project's folder or file name without extension.
#   E.g. `internal-project` references `content/project/internal-project/index.md`.
#   Otherwise, set `projects: []`.
# projects: []

# Slides (optional).
#   Associate this publication with Markdown slides.
#   Simply enter your slide deck's filename without extension.
#   E.g. `slides: "example"` references `content/slides/example/index.md`.
#   Otherwise, set `slides: ""`.
# slides: example

# Standard identifiers for auto-linking
hugoblox:
  ids:
    doi: "10.1007/978-3-031-39698-4_22"
---
