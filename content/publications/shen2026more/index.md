---
title: "More with Less: Efficient Parallel Scientific Code Translation via an Agent-Skill Workflow"
authors:
  - Jianuo Shen
  - Pengyi Xu
  - bozhang
# Workshop date
date: "2026-11-15T00:00:00Z"
# Publication type, from the CSL standard (formatted as a YAML list)
publication_types: ['paper-conference']
# Publication venue (structured)
publication:
  name: "1st International Workshop on Agentic AI for HPC (AgenticAI4HPC 2026), held with SC26"
  short_name: "AgenticAI4HPC @ SC26"
# Venue box and badges in publication lists (see layouts/_partials/views/citation.html)
# SC workshop papers are not CCF-ranked. The arXiv badge is added from `hugoblox.ids.arxiv`.
venue_abbr: "AgenticAI4HPC 2026"
abstract: Translating parallel scientific codes between HPC programming frameworks is a critical but labor-intensive task. Existing LLM-based approaches rely on fixed sequential pipelines with undifferentiated repair strategies and correctness criteria that do not match scientific computing practice. We present an agent-skill framework that separates translation, compilation diagnosis, and execution validation into three autonomous agents coordinated by a verdict-driven orchestrator, routing each failure to a targeted repair skill rather than retrying blindly. An automated output check drives the self-correction loop, complemented by an offline LLM-based verification that exposes false positives escaping compiler and runtime checks. We evaluate the framework on 30 HeCBench kernels translated bidirectionally among CUDA, OpenMP, and SYCL with three open-source LLMs. Our framework attains the higher verified correctness rate in all 18 model and direction combinations over a state-of-the-art baseline while consuming up to 52.4% fewer tokens, remaining consistent across models and directions without architectural modification.
featured: true

links:
  - type: pdf
    url: https://arxiv.org/pdf/2611.08947
  - type: code
    url: https://github.com/dinglhmds/More-with-Less-Efficient-Parallel-Scientific-Code-Translation-via-an-Agent-Skill-Workflow
  # The DOI (10.1109/SCW72768.2026.00147) wasn't active yet in December 2026, so for now this button
  # opens the paper's page at the IEEE Computer Society, as on the CV. Once the DOI works, delete this
  # link and add `doi: "10.1109/SCW72768.2026.00147"` to the identifiers below.
  - type: doi
    url: https://store.computer.org/csdl/proceedings-article/sc-w/2026/122100b008/2lkuEGyrA5O

# Standard identifiers for auto-linking
hugoblox:
  ids:
    arxiv: "2611.08947"
---
