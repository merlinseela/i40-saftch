######

AI BOILERPLATE!!!!

#####

# Contributing to saftch

Thank you for taking the time to contribute to `saftch`. This project bridges Industry 4.0 Asset Administration Shells (AAS) with real Hardware-in-the-Loop (HiL) testbeds, where determinism, clarity, and hardware safety matter.

> [!WARNING]
> **Human-in-the-Loop Policy (No AI Drive-by PRs)**
>
> All contributions must be authored, understood, and verified by a human. **Unreviewed, AI-generated "drive-by" pull requests will be closed without review.**
>
> While using tools to look up syntax or speed up routine work is fine, you are fully responsible for every line you submit. You must be able to explain your architectural decisions and why your change fits the issue. Issues labeled `good first issue` are specifically designed for manual human onboarding and must be solved by hand.

## General Workflow

We intentionally keep contribution friction low—especially for hardware and embedded engineers who prefer building over repository bureaucracy.

1. **No formal issue claiming required:** You do not need to wait for an assignment before opening a pull request. However, for larger features or architectural changes, opening a short issue or comment first helps avoid wasted effort.
2. **Read carefully and ask:** If an issue offers multiple options or leaves room for interpretation, **ask before implementing** rather than guessing or implementing contradictory approaches.
3. **Keep PRs focused:** One PR should address one clear issue or feature. Avoid mixing unrelated refactors, formatting changes, or redundant documentation into a single submission.
4. **Verify your work:** Make sure existing checks pass and that your changes do not break contracts between the SSOT, proxy, and edge components.

## Domain-Specific Guidelines

`saftch` is structured as a monorepo across distinct technical domains. For setup instructions, coding conventions, and testing rules specific to a component, please refer to the documentation inside the respective directory:

* **`ssot/`** – AAS models, JSON templates, BaSyx integration, and Anti-Corruption Layer (FastAPI proxy)
* **`edge/`** – Stateless HiL daemons, hardware targets (e.g., ZedBoard/Zynq), and device-side protocols
* **`docs/`** – Language-agnostic architecture specifications, diagrams, and roadmap documentation

## Questions & Discussions

If something in the architecture or an issue is unclear, open a discussion or comment directly on the issue. A two-minute question saves everyone hours of rework.