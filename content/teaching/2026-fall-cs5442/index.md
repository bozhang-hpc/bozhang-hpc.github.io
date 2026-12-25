---
title: "CS 5442: Parallel Computing – Fall 2026"
# Shown under the title and on the Teaching page
course_type: Dual-listed course
# First day of class; the Teaching page lists courses newest first by this date
date: 2026-08-31
# Picture under the title: featured.png in this folder. Its editable source is
# assets/media/teaching/parallel-computing-kokkos.svg. `alt_text` is read out by screen readers.
image:
  placement: 2 # keeps the picture sharp on high-resolution screens
  alt_text: "The course's programming models: OpenMP on a multicore CPU, CUDA on a GPU, Kokkos on both, and MPI across the nodes of a cluster"
# The Teaching page shows everything above <!--more--> (the description). Anything below it, such as
# the topics, appears only on this page.
---

The course covers the fundamentals of parallel and high-performance computing: the major factors that affect single-thread performance; parallel programming models for multicore processors, GPUs, and distributed-memory clusters; performance-portable programming with Kokkos, where one code runs on both CPUs and GPUs; and the implementation and performance evaluation of parallel programs.

<!--more-->

### Topics

1. Caches and data locality
2. HPC at Michigan Tech
3. Shared-memory programming with OpenMP
4. Loop transformations
5. Data dependence analysis
6. Vectorization
7. GPU programming with CUDA
8. Performance-portable programming with Kokkos
9. Message passing with MPI

### Prerequisites

Knowledge of C programming. Undergraduates also need CS 3411: System Programming or the instructor's permission. The C++ features used with Kokkos are introduced in class.
