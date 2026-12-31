# Validation and Reproduction

## Verification Scope

All 29 diagram types returned by StarUML's `getDiagramIds()` were generated and converted. Class, sequence, statechart, flowchart, ERD, mindmap, and requirement diagrams include relationships or messages. Most remaining types were tested with one or two elements; the communication diagram includes two lifelines. In addition to a frame-only synthetic timing diagram, compact output with lifelines and state segments was verified against `Website Timing` from the [official StarUML v8 samples](https://github.com/staruml/staruml-samples/tree/master/v8). Full UML/domain notation and complex relationship semantics are not guaranteed by these tests alone.

`tests/fixtures/staruml-generated.mdj`, `tests/fixtures/staruml-various.mdj`, `tests/fixtures/staruml-all-types.mdj`, and `tests/fixtures/staruml-interactions.mdj` are real verification fixtures saved from StarUML. All 52 Mermaid blocks generated from these fixtures were rendered to SVG with Mermaid 12.3.0 and Chrome.

Re-running SVG render verification requires a local `node_modules` directory containing both Mermaid and Puppeteer, plus a Chrome executable. The converter and standard unit tests do not require these dependencies.

```sh
python3 skills/staruml-mdj-export/scripts/mdj_export.py tests/fixtures/staruml-all-types.mdj -o /tmp/mdj-all-check
MERMAID_NODE_MODULES=/path/to/node_modules CHROME_BIN=/path/to/chrome \
  node skills/staruml-mdj-export/scripts/verify_mermaid.mjs /tmp/mdj-all-check
```

The script renders every Mermaid code block and exits non-zero on failure. Add `CHROME_NO_SANDBOX=1` only in environments where the Chrome sandbox cannot run.

Comparison audits across the 28 official sample diagrams and 5 real-world assignment files, along with token measurements, are documented in [official-uml-comparison.md](official-uml-comparison.md).
