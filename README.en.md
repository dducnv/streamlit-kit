[Tiếng Việt](README.md) | **English**

# Streamlit Kit — build web tools by talking to an AI

[![check](https://github.com/dducnv/streamlit-kit/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/dducnv/streamlit-kit/actions/workflows/check.yml)
[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.15](https://img.shields.io/badge/python-3.15-blue.svg)

**No coding required.** Open your AI coding tool (Claude Code, Cursor, Codex...), describe the work you want to automate in plain words, and the AI builds a **web tool that runs on your own computer**: it writes the code, installs everything, tests it and fixes errors.

**How it works:**
1. Paste one sentence into your AI tool → it downloads the kit and asks you a few questions about the tool.
2. The AI builds the tool and checks every screen and every calculation itself.
3. Double-click `run.bat` (Windows) or run `./run.sh` (macOS) → the tool opens in your browser.

**Tools you could build:**
- Merge and summarize dozens of Excel files, export a report in your template.
- Upload a file → flag missing / wrong data → download the cleaned file.
- Search, filter and chart your team's data.
- Call an AI service to draft content, summarize documents, classify customer feedback.
- Collect data from websites / APIs and export it to CSV.

**Why not just write Streamlit yourself:**
- **Ready-made rules for the AI** (`AGENTS.md` + skills): the AI asks the right questions, puts code in the right place, reads API docs before calling them and never invents formulas.
- **No Python install needed**: the first run installs everything, and every machine gets exactly the same libraries.
- **Self-checks before handing over**: opens every screen, catches common mistakes (missing timeouts, leaked keys...), re-runs calculations on sample data.
- **Key input right in the tool**: paste your API key into a box and click Save — no config files to edit.
- **A saved version after every feature**: if something breaks, just say "go back to the previous version".
- **Automatic kit updates**: when the rules and scripts improve, every tool picks up the new version.
- **Features the AI offers when you mention them** (it asks first, adds them only if you agree):
  - **Users can see the tool was checked**: the sidebar shows "Results checked: 5/5 passed", with every check on sample data listed.
  - **Tool doctor**: the AI checks up on the tool (outdated libraries, AI models about to be retired, whether calculations still hold) and fixes things before they break.
  - **Share with your team**: turn on sign-in, one account per person, and an activity log for the administrator.
  - **AI inside the tool with a spending cap**: a daily budget, anonymizing data before sending it, or a local AI for sensitive data.
  - **Documents from your own Word templates**: contracts, payslips, letters — in bulk.
  - **Send and run on a schedule**: send results by email / Telegram, "build the report every morning at 8".
- The AI talks to you and builds the interface **in your language**. Want your whole team to use it? A `Dockerfile` is included for deploying to a server.

**Quick start** — open your AI tool in the folder where you keep your projects (on Windows, `C:\Projects` works best) and paste:
> *"Create a new tool from https://github.com/dducnv/streamlit-kit. Ask me for the tool name first, clone it into a folder with that name, then follow AGENTS.md inside. Talk to me in English."*

> **New to this?** See the [illustrated step-by-step guide](https://dducnv.github.io/streamlit-kit/en/guide.html) and [example tools by job](https://dducnv.github.io/streamlit-kit/en/).

**Each tool = its own copy (clone) of this kit.**

> The kit's rules for the AI (`AGENTS.md`, `contexts/`) are written in Vietnamese. AI agents read them fine and reply to you in the language you write in.

---

## 1. CREATE A NEW TOOL FROM THIS KIT

**Option 1 — ask your AI (easiest).** Paste the quick-start sentence above. The AI asks for the tool name, downloads the kit into the right folder, detaches it from the kit repository and sets up the environment. Next time, open your AI tool **inside the tool's folder**.

**Folder name:** lowercase, no accents, no spaces, words joined with `-` — e.g. "Sales Report Tool" → `sales-report-tool`. The display name shown in the tool is set separately by the AI.

**Option 2 — type the commands yourself.** Replace `my-tool` with your tool's folder name. The first time you ask the AI to build the tool, it detaches the tool from the kit repository (so nothing is pushed there by mistake) and **updates it automatically when the kit gets a new version**.

**Windows — PowerShell** (press the Windows key, type `PowerShell`, Enter):
```powershell
mkdir C:\Projects -Force; cd C:\Projects
git clone https://github.com/dducnv/streamlit-kit.git my-tool
```

**macOS / Linux:**
```bash
git clone https://github.com/dducnv/streamlit-kit.git my-tool
```

**Option 3 — one command, no Git required.** Paste it into a terminal: it asks for the tool name, downloads the kit into `C:\Projects\<name>` (macOS / Linux: `~/Projects/<name>`) and offers to open the tool. With Git installed it uses Git (so the tool receives kit updates); otherwise it downloads an archive.

**Windows — PowerShell:**
```powershell
irm https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.ps1 | iex
```

**macOS / Linux — Terminal:**
```bash
curl -fsSL https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.sh | bash
```

**Option 4 — using Claude Code: install the plugin, then just say "make me a tool that...".** The AI introduces the kit, asks for the tool's name and installs it once you agree. Type in Claude Code:
```
/plugin install streamlit-kit --marketplace dducnv/streamlit-kit
```
Older Claude Code: `/plugin marketplace add dducnv/streamlit-kit`, then `/plugin install streamlit-kit@streamlit-kit`. Other AI tools: copy the `plugins/streamlit-kit/skills/build-tool/` folder into that tool's skills folder.

Notes:
- Want to keep your tool on your own GitHub? Create an empty repository, then ask the AI: *"push my tool to <link>"*.
- No Git on your machine? Use **Option 3**, or click **Code → Download ZIP** on GitHub, unzip it and rename the folder to `my-tool`. Without Git the tool can't save versions or receive kit updates — install Git later and ask the AI to *"link the tool to the base kit"*.
- **Windows:** use a short path that is **not inside OneDrive** (like `C:\Projects\my-tool\` above). Desktop and Documents are often synced by OneDrive, which breaks installs.

## 2. RUN THE TOOL (ONE CLICK)

| Computer | How to run |
|---|---|
| **Windows** | Double-click **`run.bat`** |
| **macOS / Linux** | Open Terminal in the folder and type `./run.sh` |

The first run takes a few minutes; after that it opens almost instantly. The script automatically:
- Downloads the **uv** installer (into your user folder, no admin rights) — uv fetches the right Python version for the tool, so **you don't need to install Python first**.
- Creates a private `.venv` environment with the exact locked library versions (identical on every machine).
- Company network blocks uv? The script falls back to the Python already on your machine (if there is none, it offers to install Python 3.12 for you).
- Creates the `config/.env` settings file and opens the tool in your browser.

Got an error? Copy the message from the black window and send it to your AI with:
> *"Read contexts/rules/environment_setup.md and fix this error."*

## 3. BUILD YOUR TOOL WITH AI

Open the tool's folder in your AI tool and describe what you want. The AI reads the rules in `AGENTS.md` on its own.

**Starting prompt:**
> *"I want a tool where I upload an Excel file, it sums the values by group, draws a chart and lets me download the result."*

**No idea yet?**
> *"I don't have an idea yet. Ask me a few questions about my work and suggest a tool."*

**Change something:**
> *"Add an export-to-Excel button and a date range filter in the sidebar."*

**Fix a bug:**
> *"Clicking the Process button shows an error, please check and fix it."*

**Go back to an earlier version** (the AI saves a version after every feature):
> *"The tool broke after the last change, go back to the previous version."*  
> *"Show me the saved versions, I want yesterday's."*

## 4. API KEYS, DATA & SECURITY

- If the tool needs an access key (API key), it shows a **"An access key is needed"** box: paste the key, click **Save**, done. No files to open. The AI tells you where to get the key.
- Keys are stored in `config/.env` on your machine and are **never** pushed to Git. Don't send that file to anyone.
- Working with **personal / sensitive data** (names, phone numbers, addresses...)? Tell the AI up front, so it never sends data to outside services without your consent.
- Sharing the tool via one link for many people? It must have a login/password — otherwise anyone with the link can use your keys (and spend your money) or see the data. See `contexts/rules/security_rules.md`.
- *(Optional)* To put the tool online for your team: ask the AI to walk you through it.

---

## FOLDER STRUCTURE

```
your-tool/
├── run.bat / run.sh        # Double-click to run on your machine
├── Dockerfile              # For deploying to a server (optional, no need to edit)
├── AGENTS.md / CLAUDE.md   # Rules for the AI
├── app.py                  # Declares the screens (PAGES)
├── pyproject.toml, uv.lock # Libraries (managed by uv) and their locked versions
├── config/                 # settings.py, .env.example, .env (real keys, never in Git)
├── src/
│   ├── pages/              # One file = one screen of the tool
│   ├── components/         # Reusable UI blocks
│   ├── services/           # API calls, data processing
│   └── utils/              # Session state, shared UI blocks
├── scripts/                # bootstrap.py (machine setup), check.py (AI self-check), update_base.py (kit updates)...
├── contexts/               # Memory for the AI: rules + feature log
├── data/                   # Static / sample data
└── outputs/                # Files the tool produces (video, images, CSV) — never in Git
```

Details for the AI: `contexts/rules/architecture_map.md`.

## FOR KIT MAINTAINERS

- Libraries and Python are managed by **uv**: `pyproject.toml` (version ranges), `uv.lock` (locked versions), `.python-version` (currently 3.15). `requirements.txt` is generated from `uv.lock` (for Docker and the pip fallback). Streamlit ≥ 1.60 ships the `developing-with-streamlit` skill for AI agents; `scripts/bootstrap.py` copies it into `.claude/skills/` and `.agents/skills/`.
- **Library updates:** Dependabot (`.github/dependabot.yml`) opens weekly PRs — minor / patch updates grouped in one PR, each major update in its own PR. PRs run through GitHub Actions; merging into `main` regenerates `requirements.txt` and releases to `stable`. Tools delete `dependabot.yml` when they detach from the kit.
- **Python upgrades:** change `.python-version` and the `FROM python:X.Y-slim` line in the `Dockerfile` (check.py fails if they differ), run `uv lock`, test, push to `main`; tools get it through kit updates and `uv sync` rebuilds `.venv`.
- Kit skills live in `.agents/skills/<name>/SKILL.md` (edit only there): `researching-before-building`, `verifying-tool-results`, `updating-from-base`. `bootstrap.py` copies them to `.claude/skills/` for Claude Code.
- `scripts/check.py` checks syntax, kit rules (SSL, hard-coded keys, missing timeouts, file length...), library locks, and opens every screen with `streamlit.testing`.
- **Releases:** just push to `main`. GitHub Actions runs the checks and `run.bat` / `run.sh` on Windows, macOS and Linux; if they **pass**, `main` is pushed to `stable` and tools pick it up in their next AI session; if they **fail**, nothing is released. `stable` is the default branch, so new clones always get a tested version.
- Every kit change is logged in **`contexts/base_changelog.md`**.
- Forking the kit: change `BASE_URL` in `scripts/update_base.py` (or set `BASE_REPO_URL`).
- `.claude/settings.json`: Claude Code permissions — safe kit commands pre-approved, asks before `git push` / `git reset --hard` / `rm -rf`, blocks reading `config/.env` and credential files.

## Contributing

Bug reports, ideas, showing off the tool you built and pull requests are all welcome — even if you don't code. See [CONTRIBUTING.md](CONTRIBUTING.md) and [Discussions](https://github.com/dducnv/streamlit-kit/discussions).
