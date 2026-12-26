---
weight: 10
title: "DataSpaces"
summary: "An Extreme Scale Data Management Framework"
tags:
  - My Research
date: '2023-07-20T00:00:00Z'
# Shown as "Last updated on ..." below the description
lastmod: '2026-12-25T00:00:00Z'

# featured.png is the architecture diagram from https://dataspaces.sci.utah.edu/ (dspaces_stack.png)
# on a white 3:2 canvas. Placement 2 only loads a larger, sharper copy of it.
image:
  placement: 2

links:
  - type: site
    label: Website
    icon: globe-alt
    url: https://dataspaces.sci.utah.edu/index.php/home
  - label: Paper
    icon: hero/document-text
    url: https://dl.acm.org/doi/abs/10.1145/1851476.1851481
  - type: code
    label: Code
    icon: brands/github
    url: https://github.com/sci-ndp/dspaces
---

DataSpaces is an open-source framework that lets the applications in a scientific workflow share data through memory instead of files. For example, a simulation can hand its output straight to an analysis code while both are still running.

My research makes DataSpaces fast and portable on heterogeneous, GPU-dense supercomputers. It includes a [staging space for Kokkos](/publications/zhang2022assembling/) that converts data layouts between applications on different hardware, [direct data movement between GPUs](/publications/zhang2023optimizing/) with GPUDirect RDMA, and a [dual channel, dual staging design](/publications/zhang2024dual/) that keeps this exchange fast across different GPU clusters.
