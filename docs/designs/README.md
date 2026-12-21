# Designs

This folder is the design history of the repo.
Each design has one folder, and there is no other system for design documents.

The files at the root of `docs/` tell how the system works now.
A design folder tells why.

## Who reads these files

The design history must not steer new work.
For how the system works now, an agent reads the files at the root of `docs/` and the code.
It reads a design folder only in these cases:

- The user asks.
- It is in a design discussion.
- Its change goes against a rule in the docs.
- It builds a part of a design whose plan has `Status: Active`.

## Structure

A design folder has the name `NNNN-<slug>`, with the next free number.
Each file in it is optional, and a small change needs no design folder.

| File | Content |
| --- | --- |
| `prd.md` | The PRD: the problem, the goals, the decisions and their reasons, and the alternatives |
| `spec.md` | The technical specification: the structure and the interfaces, so that parts from different agents fit together |
| `plan.md` | The implementation plan: the work packages, their order, and the test that shows when each one is done |
| `records/` | Word-for-word records of the design conversations, the research and the prototypes |

A long specification has one file for each part: `spec-<part>.md`.

## The PRD

- The first line after the title gives the status:
  - `Status: Draft` is a proposal.
  - `Status: Accepted` is a decision.
    A pull request that a maintainer approves changes `Draft` to `Accepted`.
  - `Status: Superseded by NNNN` is a decision that a later PRD replaced.
- A PRD holds decisions.
  The structure is in the specification, and the steps of the work are in the plan.
- When a small part of an accepted design changes, update its PRD in the pull request that makes the change.
  When a new design replaces it, write a new PRD and change the status of the old one.
- A pull request that adds or changes a `prd.md` waits for the maintainer's approval.

## The specification and the plan

These files follow the build, so they have a different life from a PRD.

- When the build shows that one of them is wrong, the pull request that finds the error corrects the file.
  A change to a decision goes into the PRD.
- The first line after the title gives the status:
  - `Status: Active` means that the build uses the file.
  - `Status: Complete` means that the work is done.
    The files at the root of `docs/` then tell how the system works, and the file is history that nobody changes.

## Records

A record shows one point in time, and nobody changes it later.
The PRD of the design holds the decisions that are in force.
