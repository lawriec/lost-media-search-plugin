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
