# claude-neko

English | [日本語](README.ja.md)

Two plugins for keeping Claude Code in tmux.

- **neko** — a cat whose face changes with how much context is left. It appears in a pane below `claude` when you start it, moves around while Claude works, and lines up kittens while subagents run
- **tree** — a directory tree in a left pane. `Enter` / right-click inserts the selected path into Claude's prompt, `y` copies it to the tmux buffer, `u` / Backspace moves up to the parent directory

Requires tmux and python3 (standard library only). Works on Linux, macOS and WSL. It assumes you start `claude` inside tmux; outside tmux, no panes are opened.

These plugins run scripts on your machine as hooks. What they do and do not do is described in [SECURITY.md](SECURITY.md).

## Install

Inside Claude Code:

```
/plugin marketplace add devil-works/claude-neko
/plugin install neko@claude-neko
/plugin install tree@claude-neko
```

### Pin a version

If you don't want to follow the latest `main`, register the marketplace with a tag in `~/.claude/settings.json`. Updates are not picked up until you change the tag yourself.

```json
{
  "extraKnownMarketplaces": {
    "claude-neko": {
      "source": {"source": "github", "repo": "devil-works/claude-neko", "ref": "v0.2.0"}
    }
  }
}
```

Tags and commits are signed with the author's SSH key. Verify with `git verify-tag v0.2.0`.

### statusLine setup (required for neko)

The cat reads a state file written by the status line script `cat.py`. Plugins cannot register a statusLine, so add it to `~/.claude/settings.json`.

```json
{
  "statusLine": {
    "type": "command",
    "command": "python3 ~/.claude/plugins/marketplaces/claude-neko/plugins/neko/cat.py",
    "padding": 0
  }
}
```

`cat.py` itself only shows the model name and current directory, quietly.

### Starting from outside tmux

Put `bin/claude-neko` on your PATH and it creates a tmux session and starts `claude` in it. Arguments are passed through to `claude`.

```
ln -s ~/.claude/plugins/marketplaces/claude-neko/bin/claude-neko ~/.local/bin/claude-neko
claude-neko --resume
```

If you are already inside tmux, nothing else is needed. Just type `claude` and the panes appear.

## Display language

The cat and tree text is available in Japanese, English, Korean and Simplified Chinese. The first of these that matches is used:

1. The `NEKO_LANG` environment variable (`ja` / `en` / `ko` / `zh`)
2. `language` in Claude Code's `~/.claude/settings.json` (`日本語`, `English`, `한국어`, `中文`, etc.)
3. The locale (`LC_ALL` / `LC_MESSAGES` / `LANG`)
4. English, if none of the above matches

The language is chosen when a pane opens. After changing it, restart Claude or reopen the pane. The `context neko` and `token` headings are not translated.

## State files

The plugins write `state-<pane>.json` / `busy-<pane>.json` / `agents-<pane>.json` to `~/.claude/statusline/`. `<pane>` is the id of the tmux pane Claude runs in (`5` for `%5`), so cats don't mix even with several sessions open at once. Per-pane files are deleted when the session ends, and when any session ends, state files not updated for over a day (left behind when Claude was killed) are deleted too. Outside tmux, shared names such as `state.json` are used. Set `NEKO_DIR` to change the location.

In the context bar, `▒` is what was already used at startup (system prompt and so on) and `█` is what the conversation has added since.

The two bars below it are the Claude.ai subscription usage limits (the 5-hour and weekly windows), with their reset times. They come straight from the `rate_limits` field passed to the statusLine, so with an API key or before the first response they show "no data yet", and once the reset time has passed they show "reset". The per-model weekly limit in `/usage` is not passed to the statusLine, so it cannot be shown.

## Development

Register your local clone as a marketplace and edits take effect directly.

```
/plugin marketplace add ~/src/claude-neko
```

After a change, run `/reload-plugins` or restart Claude.

## License

MIT
