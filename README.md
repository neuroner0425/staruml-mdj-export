<div align="center">

<img src="assets/readme-hero.svg" alt="StarUML MDJ Export — Convert StarUML .mdj projects to compact TXT, JSON, and Mermaid" width="100%" />

# StarUML MDJ Export

**Convert StarUML `.mdj` projects into token-efficient AI inputs, structured JSON, and Mermaid diagrams.**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![Dependencies: None](https://img.shields.io/badge/dependencies-stdlib%20only-2ea44f)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Token Reduction: 97.1%](https://img.shields.io/badge/token%20reduction-97.1%25-00b894)](#benchmarks--validation)

**English** · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md)

[Installation](#installation) · [How It Works](#how-it-works) · [Quick Start](#quick-start) · [Output Formats](#output-formats) · [Benchmarks](#benchmarks--validation) · [Limitations](#known-limitations)

</div>

---

## Why StarUML MDJ Export?

Raw StarUML `.mdj` files are verbose JSON trees packed with layout coordinates, view hierarchies, and duplicate references. Feeding them directly to an LLM wastes context window and makes cross-diagram relationships hard to follow.

- **97.1% fewer tokens** — 398,988 → **11,477** tokens (`o200k_base`) on the 28-diagram official StarUML UML sample.
- **Cross-diagram deduplication** — shared elements are defined once with diagram membership tags (e.g., `[1,2]`), and elements without views are kept under `[off]`.
- **Zero external dependencies** — runs locally with Python 3.9+ standard library only.
- **Standard `skills/` layout** — compatible with Claude Code Marketplace, `npx skills`, Codex, and Antigravity.

## Installation

### Claude Code Marketplace

```text
/plugin marketplace add neuroner0425/staruml-mdj-export
/plugin install staruml-mdj-export@staruml-mdj-export
```

### Skills CLI

```bash
npx skills add neuroner0425/staruml-mdj-export
```

### Local Symlink Script

```bash
git clone https://github.com/neuroner0425/staruml-mdj-export.git
cd staruml-mdj-export
bash install.sh all          # or: codex, claude, antigravity
bash install.sh --check all  # verify symlink status
```

To pull updates and verify links later, run `bash update.sh`. For target paths, legacy link migration, uninstall, and troubleshooting, see **[INSTALL.md](INSTALL.md)**.

## How It Works

![StarUML MDJ Export pipeline: design.mdj → normalize() → compact() / render() → model.ai.txt, model.compact.json, model.assets.json, model.json, model.ai.md, diagrams/*.md](assets/pipeline.svg)

## Quick Start

Run the converter against the included [banking example](examples/banking.mdj):

```bash
python3 skills/staruml-mdj-export/scripts/mdj_export.py examples/banking.mdj -o output --mode text
```

*(The root compatibility shim `python3 mdj_to_markdown.py ...` is also supported.)*

<details open>
<summary><strong>Before / After</strong> — <code>examples/banking.mdj</code> (95 lines) → <code>model.ai.txt</code> (11 lines)</summary>

**Before** (raw `.mdj` excerpt — views and model objects nested with repeated `$ref` IDs):

```json
{
  "_type": "UMLClassDiagram",
  "_id": "overview",
  "name": "Overview",
  "ownedViews": [
    { "_type": "UMLClassView", "_id": "overview-account", "model": { "$ref": "account" } },
    { "_type": "UMLClassView", "_id": "overview-customer", "model": { "$ref": "customer" } }
  ]
}
```

**After** (`output/model.ai.txt`):

```text
UML summary | off = outside diagrams | -- association ends, -> directed
Banking example
1 Class diagram Overview
2 Class diagram Account detail
[off]
Model Banking
[1,2]
Class Account
 attributes -number:String
[1]
Class Customer
```

`Account` appears once under `[1,2]` instead of being repeated per diagram, while `Banking` (no diagram view) is preserved under `[off]`.

</details>

### Reading the Compact Notation

| Token | Meaning |
| :--- | :--- |
| `[1,2]` | Element appears in diagrams `1` and `2` |
| `[off]` | Model element has no direct diagram view |
| `--` | Association connecting `end1` and `end2` |
| `->` | Directed relationship (`source` → `target`) |
| `in Owner:` | Consecutive rows grouped under the same parent owner |
| `+` `-` `#` `~` | Visibility: `public`, `private`, `protected`, `package` |
| `B>C` | Sequence message from lifeline `B` to `C` (stored view order) |

See [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md) for the full notation and schema specification.

### Example Agent Prompts

```text
# Design review
Use staruml-mdj-export to convert design.mdj into compact text (--mode text),
then review class responsibilities, coupling, and missing relationships.

# Cross-diagram consistency check
Convert system.mdj with staruml-mdj-export and check which elements appear under
[off], whether sequence messages match class operations, and list any gaps.

# Mermaid documentation
Run staruml-mdj-export on architecture.mdj with --mode all and summarize the
generated diagrams/*.md files along with any conversion warnings.
```

## Output Formats

| Goal | CLI Flag | Generated Files |
| :--- | :--- | :--- |
| Single AI review input | `--mode text` | `model.ai.txt` |
| Machine-readable summary | `--mode json` | `model.compact.json` |
| Full documentation + normalized model | `--mode all` *(default)* | `model.ai.txt`, `model.compact.json`, `model.json`, `model.ai.md`, `diagrams/*.md` |

> [!NOTE]
> Referenced embedded images and non-empty stereotype icons are extracted into `model.assets.json` and linked as `asset=model.assets.json#A1` from the compact output.

### Mermaid Support Matrix

Every diagram gets a `flowchart TD` **Diagram overview**. Dedicated Mermaid blocks are generated for:

| Diagram Type | Dedicated Mermaid | Generic `flowchart TD` Overview |
| :--- | :---: | :---: |
| Class (`UMLClassDiagram`) | Yes (`classDiagram`) | Yes |
| Sequence (`UMLSequenceDiagram`) | Yes (`sequenceDiagram`) | Yes |
| Statechart (`UMLStatechartDiagram`) | Yes (`stateDiagram-v2`) | Yes |
| Other UML / SysML / ERD / BPMN / Flowchart / Mindmap / etc. | — | Yes |

## Benchmarks & Validation

Measured with `o200k_base` on the official StarUML v8 UML sample (**28 diagrams**, **754 top-level views**) in a single `.mdj` file:

| Format | Tokens (`o200k_base`) | Reduction vs. Normalized JSON |
| :--- | ---: | ---: |
| Normalized JSON (`model.json`) | 398,988 | — |
| Compact JSON (`model.compact.json`) | 16,184 | 95.9% |
| **Compact TXT (`model.ai.txt`)** | **11,477** | **97.1%** |

All **29** diagram types returned by StarUML's `getDiagramIds()` were converted and checked. Generated Mermaid blocks (52 blocks from repository fixtures) rendered cleanly to SVG with Mermaid 12.3.0 and Chrome. See [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md).

## Repository Layout

```text
staruml-mdj-export/
├── .claude-plugin/                  # Claude Code plugin & marketplace manifests
├── plugin.json                      # Root plugin manifest
├── skills/
│   └── staruml-mdj-export/          # Skill payload (SSOT)
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── scripts/                 # Converter & Mermaid verifier
│       └── references/              # Output specs, validation & benchmarks
├── examples/banking.mdj             # Minimal multi-diagram example
├── tests/                           # Unit tests & StarUML fixtures
├── install.sh / update.sh           # Symlink installer & updater
├── mdj_to_markdown.py               # Legacy CLI compatibility shim
└── INSTALL.md / CONTRIBUTING.md
```

## Known Limitations

- **Intentional lossy summary:** `model.ai.txt` and `model.compact.json` omit original IDs, general layout coordinates, documentation text, and some domain-specific properties. Use `model.json` for full attributes/IDs and keep the original `.mdj` for visual layout.
- **Sequence message order:** Messages follow the order of stored diagram views, which can differ from visual top-to-bottom time order.
- **Timing coordinates:** `x=` values in timing diagrams are horizontal drawing positions, not time units. Read explicit ticks and time/duration constraints for actual time values.
- **Approximated Mermaid overviews:** Generic `flowchart TD` overviews render connectors as generic directed edges and do not preserve full UML multiplicities, stereotypes, or nesting semantics.

## Development

```bash
python3 -m unittest discover -s tests -v
python3 skills/staruml-mdj-export/scripts/mdj_export.py examples/banking.mdj -o output --mode all
```

CI runs on Python `3.9` and `3.13` via [`.github/workflows/tests.yml`](.github/workflows/tests.yml). For optional Mermaid SVG verification, see [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md).

## Documentation

- [INSTALL.md](INSTALL.md) — Detailed installation, verification, updates, and troubleshooting
- [skills/staruml-mdj-export/SKILL.md](skills/staruml-mdj-export/SKILL.md) — Agent skill execution instructions
- [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md) — Compact notation, JSON schema, and Mermaid coverage
- [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md) — Official StarUML v8 UML sample audit and token counts
- [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md) — Reproducing Mermaid SVG verification
- [CONTRIBUTING.md](CONTRIBUTING.md) — Contribution guidelines

## License

Released under the [MIT License](LICENSE).
