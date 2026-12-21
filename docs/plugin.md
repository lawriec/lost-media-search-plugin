# The plugin

`plugins/lost-media-search/` has only a manifest now.
The plugin starts again from a clean base, and version 2.0.0 is in development.

The manifest keeps version `1.2.1` until the first release of the new plugin.
Because of this, a user who installed version 1.2.1 keeps the full old plugin.

Version 1.2.1 is at the git tag `v1.2.1`.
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
  Claude Code reads the plugin from `plugins/lost-media-search/` in place.
  After you edit the plugin, run `/reload-plugins` in the session.
  The session also reads `AGENTS.md`, so it is a developer session.
  The registration points to the main checkout, not to a worktree.
- **As a user sees it.**
  `uv run task try` starts Claude Code in an empty temporary folder with `--plugin-dir`, so only the plugin of your current worktree loads.

## Versions

The plugin version is in `plugins/lost-media-search/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `pyproject.toml`.
Claude Code gives a user new plugin files only when the version changes.
A plugin change reaches users only through a release.
