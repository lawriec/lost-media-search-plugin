# PRDs

A PRD records a design: the problem, the goals, the requirements, the alternatives, the decisions and their reasons.
The PRDs together are the design history of this repo.
There is no other system for design documents.

`docs/living/` tells how the system works now.
A PRD tells why.

## Convention

- One file for each design: `NNNN-<slug>.md`, with the next free number.
- The first line after the title gives the status:
  - `Status: Draft` is a proposal.
  - `Status: Accepted` is a decision.
    A pull request that a maintainer approves changes `Draft` to `Accepted`.
  - `Status: Superseded by NNNN` is a decision that a later PRD replaced.
- When a small part of an accepted design changes, update its PRD in the pull request that makes the change.
  When a new design replaces it, write a new PRD and change the status of the old one.
- A PRD holds decisions.
  The steps of the work are not part of it.
- A large design can have companion files, which are part of the PRD:
  - `NNNN-<slug>-spec-<part>.md` is a technical specification.
    It gives the structure and the interfaces, so that parts from different agents fit together.
  - `NNNN-<slug>-plan.md` is the implementation plan.
    It gives the work packages, their order, and the test that shows when each one is done.
  A small design needs neither file.
- The companion files follow the build.
  When the build shows that one is wrong, the pull request that finds it corrects it.

## Records

`records/` holds word-for-word records of design conversations, and of the research and the prototypes for a design.
A record shows one point in time, and nobody changes it later.
The PRD that names a record holds the decisions that are in force.
