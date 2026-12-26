---
title: "Interoperable and Portable Input/Output Abstraction for In Situ Workflows Based on Graphics Processing Unit"
authors:
  - bozhang
# The title page says May 2024, without a day, so the page hides the full date
date: "2024-05-01T00:00:00Z"
show_date: false
# Publication type, from the CSL standard (formatted as a YAML list)
publication_types: ['thesis']
# Publication venue (structured)
publication:
  name: "Ph.D. Dissertation, The University of Utah"
# Venue box in publication lists (see layouts/_partials/views/citation.html)
venue_abbr: "Ph.D. Thesis"
# From the final version (ProQuest)
abstract: |-
  The extreme-scale computing landscape is increasingly dominated by High Performance Computing (HPC) systems equipped with Graphics Processing Units (GPUs). In situ workflows that employ memory-to-memory inter-application data exchanges have emerged as an effective approach to alleviate the disparity between computation capability and Input/Output (I/O) bandwidth of these systems. However, coupled in situ workflows still cannot productively leverage the GPUs on modern HPC clusters due to two outstanding challenges: interoperability across heterogeneous execution backends and performance portability.

  Since in situ workflow consists of several scientific applications as its components that exchange shared data through high-speed interconnects, the challenges are not limited to individual components but also extended to the I/O between components. First, porting an in situ workflow to GPU is typically a progressive process in which some components have already been ported while others are still left as legacies. Components running on heterogeneous execution backends require different data layout for optimal individual performance. This may necessitate data layout transformations when moving data between execution platforms in order to maintain overall workflow performance. Second, the vanilla solution to the GPU-related I/O cross components employs a sequential GPU ⇌ CPU ⇌ network pathway, which slows down the performance due to the nonessential data movement to/from the CPU. In addition, the CPU involvement requires domain scientists to program data transfers between GPUs and CPUs using low-level APIs, and such a programming approach often results in ad hoc solutions that are limited in both interoperability and portability, especially in cases with large numbers of variables or complex I/O patterns. Third, extremely heterogeneous hardware configurations even increase the difficulty for GPU-related inter-application I/O to maintain a portable performance across different HPC systems.

  In order to address the above challenges, this dissertation presents Dataspaces-GPU, an interoperable and portable I/O abstraction for GPU-based in situ workflow. Specifically, Dataspaces-GPU is a GPU-aware runtime framework that incorporates heterogeneity semantics and interoperates with conventional CPU components. Dataspaces-GPU automates the on-the-fly data layout conversions for heterogeneous applications, and uses a self-adaptive approach to save the time-to-solution and memory footprint. Dataspaces-GPU also optimizes the inter-application I/O using GPUDirect RDMA and GPU data object reassembly kernel. Furthermore, Dataspaces-GPU addresses the I/O performance portability issue across HPC clusters by leveraging both the local CPUs and remote servers to build a hierarchical joint staging area. The research concepts and software prototypes have been evaluated using synthetic and real application workflows on production GPU clusters.
featured: false

links:
  - type: source
    url: https://search.proquest.com/openview/4e8a39690018e151bbe3b3076deb0aa2/1?pq-origsite=gscholar&cbl=18750&diss=y
---
