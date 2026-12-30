---
name: staruml-mdj-export
description: Convert saved StarUML .mdj projects into compact AI input, lightweight JSON, or per-diagram Mermaid and normalized JSON. Use for MDJ analysis, documentation, and conversion.
license: MIT
---

# StarUML MDJ Export

Run the bundled converter with Python 3.9 or later against the saved MDJ. Resolve the script relative to this SKILL.md. Use a fresh output directory per input unless the user specifies a destination. Existing matching files are overwritten and stale files are retained.

```sh
python3 "<skill-dir>/scripts/mdj_export.py" "<input.mdj>" -o "<output-directory>" --mode text
```

- Use `--mode text` for one primary AI input, `model.ai.txt`. Numbered groups record diagram membership, `off` means no diagram view, and indented rows under `in Owner:` share that owner.
- Use `--mode json` for the same summary in machine-readable arrays.
- Use `--mode all` for per-diagram Mermaid, normalized `model.json`, and both compact formats. Read the conversion notes. The generic Mermaid overview can approximate relationship notation and direction.
- The optional `model.assets.json` holds referenced embedded images and stereotype icons. Sequence messages use stored view order. Timing coordinates describe drawing positions. Read explicit ticks and constraints for time values.

Check the requested files exist and compare the diagram list with the input. Report the paths, diagram count, and limitations that affect the requested use. Consult [output formats](references/output-formats.md) for notation, schema, or semantic coverage, and [validation](references/validation.md) when checking Mermaid renders or supported diagram types.
