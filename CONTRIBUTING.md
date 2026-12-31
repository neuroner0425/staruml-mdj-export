# Contributing Guide

## Development Setup

Python 3.9 or later and a local clone of this repository are required. Start from the repository root:

```sh
python3 -m unittest discover -s tests -v
python3 skills/staruml-mdj-export/scripts/mdj_export.py examples/banking.mdj -o output --mode all
```

## Verifying Changes

- When modifying MDJ parsing or compact output, compare original source fields against the converted result. Add small synthetic MDJ files or in-memory models to regression tests to reproduce the issue.
- When multiple diagrams share an element, verify diagram membership tags and references together. For sequence diagrams, verify stored view message order; for timing diagrams, verify explicit ticks/constraints and coordinates.
- When modifying Mermaid output, verify SVG rendering according to the [validation guide](skills/staruml-mdj-export/references/validation.md). Mermaid and Chrome are only required for that verification step.
- Keep `skills/staruml-mdj-export/SKILL.md` focused on what an agent needs to run and judge the skill. Put detailed notation, schemas, and verification procedures under `skills/staruml-mdj-export/references/`.

When sharing changes, include the input type, expected output, actual output, and reproduction command. Use small synthetic fixtures for new test data so no personal project data, absolute paths, or unverified third-party material enters the repository.
