# Contributing

Contributions are welcome: bug reports, ideas, research and code.
You can use any editor and any workflow, with or without an AI tool.
`AGENTS.md` holds instructions for coding agents, and you do not need an agent to contribute.

## Issues and discussions

- Open a GitHub issue for a bug, a feature, a piece of research or a maintenance task.
  For research, give the question, the scope and the condition that makes it done.
- Open a GitHub Discussion for an informal conversation about a design or an idea.

## Set up

You need `uv` and `git`.

```bash
uv run task install
```

The command installs the locked Python and tools, and the git hooks.
`docs/development.md` gives the details.

## Make a change

1. Make a branch.
   A branch in this repo has the name `<type>/<slug>`, where `<type>` is a Conventional Commits type, for example `fix/archive-date`.
   A branch in a fork can have any name.
2. Make the change, with tests for new code in `harness/`.
3. Run `uv run task check` and `uv run task test`.
   The git hooks run the same checks when you commit and push.
4. Open a pull request, and write text in each section of the template.
   The title is a Conventional Commit, for example `fix: read the archive date correctly`, because the squash merge uses it as the commit message.
5. CI runs the checks and the tests.
   A maintainer reviews the pull request and merges it.

## Writing

The docs and the skills use ASD-STE100 Simplified Technical English: short sentences, one meaning for each word, and the active voice.
Do your best, and a maintainer helps with the style in the review.

`GLOSSARY.md` at the repo root holds the words of the lost media domain.
Use its words in docs, skills, tests and code.
When you need a word that it does not have, add the word in your pull request.
The file starts when the first word is settled.

## Designs

A PRD records a design: the problem, the alternatives and the decisions made.
It is the file `prd.md` in a folder of `docs/designs/`.
Add or update a PRD in the same pull request as the change.
For a large design, you can first open a pull request that holds only the PRD, so the review of the design comes before the code.
`docs/designs/README.md` gives the convention.
