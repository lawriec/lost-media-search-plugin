# Hardening candidates

Each item is a gate that we decided not to add yet.
Add one only when there is evidence: a problem that the current gates did not stop.
If you find such evidence, tell the user, and give the item and the evidence.

## A pull request weakens a gate

- **Now:** a written rule in `AGENTS.md`, and CI runs every check again.
- **Gap:** a pull request can change a gate and pass.
  For example, it adds a ruff rule to the ignore list, lowers the coverage level, raises a file length limit, removes a CI step, or adds a suppression comment.
- **Hardening:** a required check that runs from the `main` copy of its script.
  It finds a change to the tool settings, the hooks, the task file, `.github/`, `harness/`, or a new suppression comment.
  Then a protected GitHub environment holds the merge until the user approves it.

## An agent uses admin rights

- **Now:** agents use the user's `gh` token, which has admin rights.
- **Gap:** an agent can approve its own gate change, or change the ruleset of `main`.
- **Hardening:** a second token for agents, with no admin rights.

## A skill names a file that does not exist

- **Now:** rumdl rule MD057 checks the relative Markdown links.
- **Gap:** a path in a code span, such as `scripts/query.py`, has no check.
- **Hardening:** a `harness` check that each path in a skill exists.
  Add it when the first skill names files in code spans.

## The prose drifts from STE

- **Now:** a written rule in `AGENTS.md`.
- **Hardening:** a Vale style with the mechanical rules: sentence length, contractions, and words that STE does not permit.

## The tests become slow

- **Now:** one test suite, which runs on each push.
- **Hardening:** lanes: a script maps the changed paths to the tests that they need, and the pre-push hook and CI use that script.

## An external link breaks

- **Now:** rumdl checks the links inside the repo, but not the `https://` links.
- **Gap:** a skill can point to an archive or a forum that moved or closed.
- **Hardening:** an on-demand task that checks the external links, for example with lychee.
  Keep it out of CI, because a website that changes would fail a pull request that did not change it.

## An agent does not review its own diff

- **Now:** a written rule in `AGENTS.md`, and a reminder on each push.
- **Gap:** an agent can open a pull request with no review of its own diff.
- **Hardening:** a CI check that a pull request from an agent has a `Review` section with text.
  The check must not apply to other contributors.
