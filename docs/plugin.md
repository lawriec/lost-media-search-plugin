# The plugin

The plugin and the marketplace have the name `lost-media-toolkit`.
The plugin is in `plugins/lost-media-toolkit/`, and its skill `lost-media-search` holds the toolkit in `skills/lost-media-search/toolkit/`.
`docs/toolkit.md` tells how the toolkit works.
Version 2.0.0 is in development.

The manifest keeps version `1.2.1` until the first release of the new plugin.
Because of this, a user who installed version 1.2.1 keeps the full old plugin.

Version 1.2.1 is at the git tag `v1.2.1`, where the plugin and the marketplace have the name `lost-media-search`.
To install it:

```text
/plugin marketplace add lawriec/lost-media-search-plugin#v1.2.1
/plugin install lost-media-search@lost-media-search
```

The plugin folder holds only `.claude-plugin/`, `skills/`, `scripts/` and `README.md`.
`harness plugin-contents` checks this, and it also stops an `AGENTS.md` or a `CLAUDE.md` at any depth.

## How the plugin loads in development

- **In the repo.**
  `uv run task install` registers this checkout as a local marketplace in `.claude/settings.local.json`, which git ignores.
  Claude Code reads the plugin from `plugins/lost-media-toolkit/` in place.
  After you edit the plugin, run `/reload-plugins` in the session.
  The session also reads `AGENTS.md`, so it is a developer session.
  The registration points to the main checkout, not to a worktree.
- **As a user sees it.**
  `uv run task try` starts Claude Code in an empty temporary folder with `--plugin-dir`, so only the plugin of your current worktree loads.

## The licence

The licence is MIT.
Its text is in `LICENSE` at the repo root, and that file is the source.
`plugin.json`, `marketplace.json`, the `pyproject.toml` of the toolkit, the `pyproject.toml` at the repo root and the frontmatter of `SKILL.md` name it in the field `license`.
The licence asks that its text goes with each copy, and a harness can copy only the skill folder.
Thus the skill folder holds a copy, `LICENSE`, and the hook `licence copy` (`harness copies`) fails when it is not equal to the source.

## Versions

The plugin version is in `plugins/lost-media-toolkit/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, the `pyproject.toml` of the toolkit and the `pyproject.toml` at the repo root.
`uv.lock` also records the version of the two packages, and `uv run task release` updates it.
Claude Code gives a user new plugin files only when the version changes.
A plugin change reaches users only through a release.
