---
# Leave the homepage title empty to use the site title
title: ''
summary: Bo Zhang is an assistant professor in the Department of Computer Science at Michigan Technological University. Bo is looking for self-motivated Ph.D. students who are interested in the areas of HPC, LLM-based code translation, cloud computing, and digital twins.
date: 2022-10-24
type: landing

sections:
  - block: resume-biography-3
    id: about
    content:
      # Choose a user profile to display (a file name within `data/authors/`)
      username: bozhang
      text: ''
      button:
        text: Download CV
        url: https://www.bozhang-hpc.com/cv/BoZhang_CV.pdf
      headings:
        about: 'Biography'
        education: 'Education'
        interests: 'Interests'
        skills: 'Skills'
      # Highlighted roles under the affiliation, and skill groups under the interests: both are
      # local additions to the hero (layouts/_partials/hbx/blocks/resume-biography-3/block.html)
      highlights:
        - text: Steward of DeepBlizzard
          caption: Michigan Tech's NSF-funded GPU cluster
          icon: server-stack
          url: https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2215734
          title: "DeepBlizzard: Michigan Tech's GPU-accelerated HPC cluster (NSF MRI Award #2215734)"
      # A skill is a name, or { name, url, note, highlight }
      skills:
        - name: Coding
          icon: code-bracket
          items: ['**C/C++**', CUDA, MPI, Kokkos, Python]
        - name: HPC Platforms
          icon: server-stack
          items:
            - name: Perlmutter@NERSC
              url: https://www.nersc.gov/systems/perlmutter/
            - name: Polaris@ALCF
              url: https://www.alcf.anl.gov/polaris
            - name: Frontera/Longhorn/Lonestar6@TACC
              url: https://www.tacc.utexas.edu/systems/frontera/
            - name: Casper/Cheyenne@NCAR
              url: https://ncar-hpc-docs.readthedocs.io/en/latest/
            - name: Amarel/Caliburn@Rutgers
              url: https://it.rutgers.edu/research-computing/
            - name: Notchpeak/Kingspeak@Utah
              url: https://www.chpc.utah.edu/resources/HPC_Clusters.php
            - name: Superior/Portage@MichiganTech
              url: https://www.mtu.edu/it/hpc/
            - name: DeepBlizzard@MichiganTech
              url: https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2215734
              note: Steward
              highlight: true
        - name: Languages
          icon: language
          items: [English, Chinese]
    design:
      # Hero background: slanted gold panel behind the photo (see assets/css/custom.css)
      css_class: "hero-panel"
      name:
        size: md
      avatar:
        size: medium
        shape: circle

  - block: markdown
    id: students
    content:
      title: 'Prospective Students'
      text: |-
        <div class="mtu-callout">

        I am looking for self-motivated Ph.D. students who are interested in the areas of HPC, LLM-based code translation, cloud computing, and digital twins. Interested candidates are strongly encouraged to contact me by [email](mailto:bo.zhang@mtu.edu) with their resume and transcripts.

        </div>
    design:
      columns: '1'

  - block: collection
    id: papers
    content:
      title: Recent Publications
      text: ''
      filters:
        folders:
          - publications
        exclude_featured: false
    design:
      view: citation

  - block: collection
    id: featured
    content:
      title: Featured Publications
      filters:
        folders:
          - publications
        featured_only: true
    design:
      view: article-grid
      # Exactly three cards share one row on wide screens (see assets/css/custom.css)
      columns: 2
      # Show whole figures (letterboxed) instead of cropping them to 16:9
      fill_image: false

  - block: map
    id: contact
    content:
      title: Contact
      location:
        lat: 47.11837675306897
        lng: -88.54692985407122
        address: |-
          Rekhi Hall 307, 1400 Townsend Drive
          Houghton, Michigan 49931
          United States
      zoom: 15
      cta:
        email: bo.zhang@mtu.edu
    # Interactive blocks need a `design` section, or they fail to render
    design:
      layout: side-by-side
      height: md

  # Where the site's visits come from, next to Contact. Appears once there are 10 page visits (see README.md)
  - block: visitors
    id: visitors
    content:
      title: Visitors
---
