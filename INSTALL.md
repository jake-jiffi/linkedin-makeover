# Installing linkedin-makeover

Three ways. Pick one.

It needs Python 3.9 or later for the export analyser. Macs and most Linux machines already have it: run `python3 --version` to check. On Windows, install it from [python.org](https://www.python.org/downloads/) and use `py` where these docs say `python3`.

For banners, any of these works: Chrome, Chromium or Edge installed, or `pip install playwright`, or `pip install pillow`. With none of them, the skill gives you a Canva brief instead.

To let Claude make the edits for you, connect [Claude in Chrome](https://claude.com/chrome) or turn on computer use. Without either, you get a copy-paste checklist.

## 1. Claude Code plugin

```text
/plugin marketplace add jake-jiffi/linkedin-makeover
/plugin install linkedin-makeover@jake-jiffi
```

Start a fresh session so it loads.

## 2. Ask Claude Code to install it from GitHub

Paste this into Claude Code:

```text
Please install the Claude Code skill from https://github.com/jake-jiffi/linkedin-makeover at the user level, so it works in every project.

1. Before you install anything, read the skill's files and tell me in plain English what it does and whether anything in it runs commands or touches my files. It includes two Python scripts, scripts/analyse_export.py and scripts/render_banner.py: read them and tell me what they read, what they write and whether they use the network.

2. Download the repo to a temporary folder (git clone, or the zip from GitHub if git isn't available). Copy skills/linkedin-makeover to ~/.claude/skills/linkedin-makeover/ so SKILL.md sits directly in it with scripts/, templates/ and references/ beside it. On Windows, ~ is my user folder. If it's already there, show me what would change and ask before replacing it. Delete the temporary folder when you're done.

3. Check that python3 --version prints 3.9 or later, and tell me whether Chrome, Chromium, Edge, Playwright or Pillow is available for banners. Don't install anything else.

4. Show me the final folder structure, then tell me to start a fresh session so it loads.
```

## 3. Claude apps (desktop or claude.ai)

1. Download [the repo as a zip](https://github.com/jake-jiffi/linkedin-makeover/archive/refs/heads/main.zip) and unzip it.
2. Zip up just the `skills/linkedin-makeover` folder, so `SKILL.md` is at the top of that folder inside the zip.
3. In Claude, open Settings, find Skills, and upload the zip.
4. Start a new chat and say: *"Give my LinkedIn a makeover."* Attach your export zip if you have it.

The claude.ai sandbox has no Chrome, so banners render with Pillow there.

## Uninstall

- Plugin: `/plugin uninstall linkedin-makeover@jake-jiffi`
- Manual install: delete `~/.claude/skills/linkedin-makeover/`
- Claude apps: remove it under Settings → Skills
