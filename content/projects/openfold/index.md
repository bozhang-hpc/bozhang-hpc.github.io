---
weight: 20
title: "OpenFold"
summary: "A faithful but trainable PyTorch reproduction of DeepMind's AlphaFold 2."
tags:
  - Collaboration
date: '2023-07-20T00:00:00Z'
# Shown as "Last updated on ..." below the description
lastmod: '2026-12-25T00:00:00Z'

links:
  - type: site
    label: Website
    icon: globe-alt
    url: https://openfold.io/
  - label: Paper
    icon: hero/document-text
    url: https://doi.org/10.1038/s41592-024-02272-z
  - type: code
    label: Code
    icon: brands/github
    url: https://github.com/aqlaboratory/openfold
---

OpenFold is an open-source, trainable PyTorch reproduction of AlphaFold&nbsp;2, DeepMind's model for predicting a protein's 3D structure from its amino-acid sequence. Because its training code and data are public, researchers can retrain it for new tasks and study how it learns.

I worked on speeding up OpenFold on GPU-dense supercomputers at the Texas Advanced Computing Center (TACC) in summer 2022. I fixed checkpointing and restart for time-limited runs, and explored scalable optimizers such as LAMB and K-FAC to train it faster. [Our paper](/publications/ahdritz2022openfold/) appeared in *Nature Methods* in 2024.
