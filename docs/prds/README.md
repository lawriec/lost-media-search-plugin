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

## Specifications and plans

A large design also has a technical specification and an implementation plan.
They are in their own folders, because they have a different life from a PRD: they follow the build.
A small design needs neither.

- `docs/specs/NNNN-<slug>-<part>.md` is a technical specification, with the number of its PRD.
  It gives the structure and the interfaces, so that parts from different agents fit together.
- `docs/plans/NNNN-<slug>.md` is the implementation plan.
  It gives the work packages, their order, and the test that shows when each one is done.
- When the build shows that one of these files is wrong, the pull request that finds the error corrects the file.
  A change to a decision goes into the PRD, with the maintainer's approval.
- The first line after the title gives the status:
  - `Status: Active` means that the build uses the file.
    An agent reads it only when it builds a part of that design.
  - `Status: Complete` means that the work is done.
    `docs/living/` then tells how the system works, and the file is history that nobody changes.

## Who reads these files

The design history must not steer new work.
An agent reads `docs/living/` for how the system works now.
It reads a PRD, a record, or a specification or a plan with the status `Complete` only when the user asks, in a design discussion, or when its change goes against a rule in `docs/living/`.

## Records

`records/` holds word-for-word records of design conversations, and of the research and the prototypes for a design.
A record shows one point in time, and nobody changes it later.
The PRD that names a record holds the decisions that are in force.
