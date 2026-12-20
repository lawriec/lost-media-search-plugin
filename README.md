# Lost media search

A plugin for Claude Code that helps you find lost, obscure and unidentified media.

The plugin starts again from a clean base, and version 2.0.0 is in development.
The last full version is 1.2.1.
To install it, type these commands in Claude Code:

```text
/plugin marketplace add lawriec/lost-media-search-plugin#v1.2.1
/plugin install lost-media-search@lost-media-search
```

## Set up for development

You can give this section to your own agent.

1. Install `uv`: <https://docs.astral.sh/uv/getting-started/installation/>.
2. Optional, for the plugin commands: install Claude Code and Node.js.
3. Clone the repo, and in its folder run `uv run task install`.
   You can run it again with no damage.
4. Check that the set-up works: `uv run task check` and `uv run task test`.

No secrets are necessary.
`CONTRIBUTING.md` tells how to contribute, and `docs/living/development.md` gives the details.
`AGENTS.md` holds the instructions for coding agents.
