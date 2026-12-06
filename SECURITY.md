# Security

English | [日本語](SECURITY.ja.md)

These plugins run shell scripts and Python on your machine as hooks.
Everything they do is written down here so you know what to expect before installing.
The code is about 700 lines in total, so reading it to check is recommended.

## What they do

| Area | Details |
|---|---|
| Runs | `bash`, `python3` (standard library only), `tmux` |
| Writes | Only `state[-<pane>].json` / `busy[-<pane>].json` / `agents[-<pane>].json` / `.lock` under `~/.claude/statusline/` (`<pane>` is the tmux pane id; a session deletes its own pane's files when it ends, along with state files not updated for over a day) (changeable with `NEKO_DIR`) |
| tmux | Creates and removes panes in its own window, inserts paths into the prompt with `send-keys`, `set-buffer` |
| Reads | tree reads only file names in the directories it shows (starting from its root, or a parent you move up to with `u`), never file contents. To pick the display language, only the `language` value of `~/.claude/settings.json` (under `CLAUDE_CONFIG_DIR` if set) is read |

## What they don't do

- No network access (`urllib` / `requests` / `curl` and the like are never used)
- No `sudo` or privilege escalation
- Hooks write nothing to stdout, so there is no path for injecting text into Claude's context
- No files outside `~/.claude/statusline/` are modified. Settings files are never touched
- No external packages are installed. The only dependencies are `tmux` and `python3`

The statusLine script `cat.py` reads the JSON that Claude Code passes to it and shows the model name and current directory at the bottom of the screen. For the cat pane, it writes only the context usage, model name, session ID and subscription usage limits (percentage and reset time) to the state file.

## Tamper protection

- Releases are made with tags, and tags and commits are signed with the author's SSH key
- The `main` branch forbids force-pushes and deletion, and accepts only signed commits
- Pinning a tag when you install is recommended (see "Pin a version" in [README.md](README.md))

Verifying the signature:

```
git clone https://github.com/devil-works/claude-neko
cd claude-neko
git verify-tag v0.2.0
```

The author's signing key is registered as an SSH signing key on the GitHub account devil-works, so commits and tags on GitHub show a Verified badge.

## Reporting

If you find a problem, please report it through a GitHub Issue or a Security Advisory.
