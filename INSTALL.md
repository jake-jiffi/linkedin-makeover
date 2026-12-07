# Installing linkedin-makeover

Five ways. The first three need nothing but Claude. The last two are for Claude Code.

For Claude Code installs, it needs Python 3.9 or later for the scripts. Macs and most Linux machines already have it: run `python3 --version` to check. On Windows, install it from [python.org](https://www.python.org/downloads/) and use `py` where these docs say `python3`.

For banners, any of these works: Chrome, Chromium or Edge installed, or `pip install playwright`, or `pip install pillow`. With none of them, the skill gives you a Canva brief instead.

To let Claude make the edits for you, connect [Claude in Chrome](https://claude.com/chrome) or turn on computer use. Without either, you get a copy-paste checklist.

## 1. Paste a prompt into Claude (no install)

Works in the Claude app and on claude.ai. Open a new chat and paste:

```text
I'd like help building a stronger LinkedIn profile, using the free LinkedIn Makeover guide.

Read the whole guide first and follow it step by step, including its approval steps:
https://raw.githubusercontent.com/jake-jiffi/linkedin-makeover/main/app/linkedin-makeover-guide.md

If you can't open that link, tell me and I'll attach the file instead.
```

Attach your export zip to the same message if you have it. If Claude can't open the link, download [the guide](https://github.com/jake-jiffi/linkedin-makeover/raw/main/app/linkedin-makeover-guide.md) and attach it.

The guide is the whole skill in one file. With code execution on, Claude fetches and runs the helper scripts from this repo; without it, it reads your export directly.

## 2. A Claude Project (best for coming back to it)

1. Create a Project and add [the guide](https://github.com/jake-jiffi/linkedin-makeover/raw/main/app/linkedin-makeover-guide.md) to its files.
2. Paste into the Project's instructions: *Follow linkedin-makeover-guide.md for anything about my LinkedIn profile. Start each chat by asking what's changed since last time.*
3. At the end of each chat, ask Claude for the updated `credibility-plan.md` and add it to the Project's files in place of the old one, so the next chat picks up where you stopped.

## 3. Upload it as a skill

1. Download [linkedin-makeover-skill.zip](https://github.com/jake-jiffi/linkedin-makeover/raw/main/app/linkedin-makeover-skill.zip). Leave it zipped.
2. In Claude, open **Settings → Capabilities** and turn on **Code execution and file creation** (newer layouts call it **Create and edit files**). On Team or Enterprise plans an owner may need to allow skills.
3. Open **Customize → Skills**, click **+**, then **Create skill → Upload a skill**, and pick the zip.
4. Start a new chat and say: *"Help me get more credible on LinkedIn."*

The claude.ai sandbox has no Chrome, so banners render with Pillow there.

## 4. Claude Code plugin

```text
/plugin marketplace add jake-jiffi/linkedin-makeover
/plugin install linkedin-makeover@jake-jiffi
```

Start a fresh session so it loads.

## 5. Ask Claude Code to install it from GitHub

Paste this into Claude Code:

```text
Please install the Claude Code skill from https://github.com/jake-jiffi/linkedin-makeover at the user level, so it works in every project.

1. Before you install anything, read the skill's files and tell me in plain English what it does and whether anything in it runs commands or touches my files. It includes two Python scripts, scripts/analyse_export.py and scripts/render_banner.py: read them and tell me what they read, what they write and whether they use the network.

2. Download the repo to a temporary folder (git clone, or the zip from GitHub if git isn't available). Copy skills/linkedin-makeover to ~/.claude/skills/linkedin-makeover/ so SKILL.md sits directly in it with scripts/, templates/ and references/ beside it. On Windows, ~ is my user folder. If it's already there, show me what would change and ask before replacing it. Delete the temporary folder when you're done.

3. Check that python3 --version prints 3.9 or later, and tell me whether Chrome, Chromium, Edge, Playwright or Pillow is available for banners. Don't install anything else.

4. Show me the final folder structure, then tell me to start a fresh session so it loads.
```

## Uninstall

- Plugin: `/plugin uninstall linkedin-makeover@jake-jiffi`
- Manual install: delete `~/.claude/skills/linkedin-makeover/`
- Claude apps: turn it off or delete it under Customize → Skills
