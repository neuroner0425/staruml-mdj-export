# Installation Guide

[Back to README](README.md) · [한국어 README](README.ko.md)

## Requirements

- **Python 3.9+** available in the agent's environment (standard library only — no `pip install` needed; the skill runs its bundled converter automatically)
- **Optional (Mermaid SVG verification only):** local Mermaid, Puppeteer, and Chrome (see [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md))

## Claude Code

```text
/plugin marketplace add neuroner0425/staruml-mdj-export
/plugin install staruml-mdj-export@staruml-mdj-export
```

Manifests shipped in this repository:
- [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json)
- [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json)

## OpenAI Codex

```bash
codex plugin marketplace add neuroner0425/staruml-mdj-export
codex plugin add staruml-mdj-export@staruml-mdj-export
```

Manifest shipped in this repository:
- [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json)

## Antigravity

```bash
npx skills add https://github.com/neuroner0425/staruml-mdj-export -a antigravity
```

## Cursor

Open **Settings → Rules → Add Rule → Remote Rule (GitHub)** and enter:

```text
neuroner0425/staruml-mdj-export
```

## Universal CLI

```bash
# Skills CLI (auto-discovers skills/staruml-mdj-export/SKILL.md)
npx skills add https://github.com/neuroner0425/staruml-mdj-export

# GitHub CLI
gh skill install neuroner0425/staruml-mdj-export
```

## Local Symlink Script (`install.sh`)

For local checkouts or offline environments:

```bash
git clone https://github.com/neuroner0425/staruml-mdj-export.git
cd staruml-mdj-export
bash install.sh all
```

| Agent | Install | Target Path |
| :--- | :--- | :--- |
| Codex | `bash install.sh codex` | `~/.agents/skills/staruml-mdj-export` |
| Claude Code | `bash install.sh claude` | `~/.claude/skills/staruml-mdj-export` |
| Antigravity | `bash install.sh antigravity` | `~/.gemini/config/skills/staruml-mdj-export` |
| All three | `bash install.sh all` | All paths above |

### Check, Update, and Uninstall

```bash
# Check symlink status without modifying anything
bash install.sh --check all

# Pull latest changes and verify links
bash update.sh

# Remove symlinks pointing to this repository
bash install.sh --uninstall codex   # or claude, antigravity, all
```

### Legacy Link Migration

- If an older symlink pointed to the **repository root** instead of `skills/staruml-mdj-export`, running `bash install.sh <agent>` updates it automatically.
- If an older symlink named `mdj-to-markdown` points to this repository, reinstalling removes it automatically.

## Troubleshooting

| Symptom | Cause / Fix |
| :--- | :--- |
| `Install failed: another file or link exists` | Another file or symlink already exists at the target path. Inspect or remove it manually before re-running `install.sh`. |
| `Legacy root symlink detected` | Run `bash install.sh <agent>` to repoint the symlink to `skills/staruml-mdj-export`. |
| `Error: Input must be a StarUML Project with an _id.` | The input JSON is not a saved StarUML `.mdj` project root (`_type: "Project"` with `_id`). Re-save from StarUML. |
| Stale files remain in output directory | The bundled converter overwrites matching filenames and retains unrelated files. Ask the agent to write to a fresh output directory per run. |
