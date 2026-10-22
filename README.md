# guidesync

**Auto-maintain a "start here" `CLAUDE.md` / `AGENTS.md` in every project folder, so coding agents always know which docs to read first.**
每個專案資料夾自動維護一份「開工必讀」CLAUDE.md／AGENTS.md，agent 一進資料夾就知道先讀哪些文件，不用重新摸索。

Claude Code loads `CLAUDE.md` from the folder it works in; Codex and many other agents read `AGENTS.md`.
If you have dozens of project folders, hand-written guide files go stale the day someone adds a new spec or
handover note — and the next agent session starts from zero again.

guidesync scans each project folder, finds the docs that matter, and rewrites the guide **only when something changed**.
We run it hourly over ~60 project folders.

## Install

```bash
pip install git+https://github.com/junglin830/guidesync
guidesync --help
```

Or just copy the single `.py` file — it has no dependencies.

## What you get

```markdown
<!-- AUTO:guidesync -->
# 41_saint-cloth — start here

## Playbooks / how-to (read before changing anything)
- `PLAYBOOK_add_new_zodiac.md` — How to add a new zodiac armor model

## README
- `README.md` — Saint Cloth gallery

## Latest handover notes
- `HANDOFF.md` — 2026-09-12 · Sagittarius first version

<!-- MANUAL -->
Project-specific rules you write here are kept forever.
```

- Sections: playbooks/runbooks → README → specs (newest first) → latest handover notes, each with the file's first heading as a one-line description.
- Looks in the folder and its `docs/` sub-folder; ignores `.bak` / temp files.
- **Never touches hand-written files** (no AUTO marker). Text below `<!-- MANUAL -->` is preserved.
- Writes both `CLAUDE.md` and `AGENTS.md` by default (configurable).
- Idempotent — unchanged files are not rewritten, so no noisy diffs.
- Per-project or regex-matched shared skills, plus a global footer, via config.
- CJK file names work (tested on Windows). Standard library only, Python 3.8+.

## Usage

```bash
python guidesync.py ~/work                    # each sub-folder of ~/work is a project
python guidesync.py ~/work --dry              # preview
python guidesync.py ~/work --config guidesync.json --log guidesync.log
```

Run it on a schedule:

```bash
# cron (Linux/macOS): every hour
0 * * * * python3 /path/guidesync.py ~/work --log ~/guidesync.log
```

```powershell
# Windows Task Scheduler, hourly, no console window (pythonw)
schtasks /Create /SC HOURLY /TN guidesync /TR "pythonw C:\tools\guidesync.py D:\work"
```

## Config

See [`guidesync.example.json`](./guidesync.example.json):

| Key | Default | Meaning |
|---|---|---|
| `outputs` | `["CLAUDE.md","AGENTS.md"]` | files to maintain |
| `project_pattern` | `^[^._].*` | which sub-folders count as projects (e.g. `^\d{2}_.+`) |
| `doc_dirs` | `[".","docs"]` | where to look for docs |
| `sections` | playbooks / README / specs / handover | title, filename regexes, limit, `newest` |
| `extra` | `{}` | folder name (or regex) → extra lines, e.g. shared skills |
| `footer` | `[]` | lines added to every guide |

## Tests

```bash
python tests/test_guidesync.py
```

## License

MIT
