# Output Formats

## Compact TXT and JSON

- The header lists diagram number, type, and name. `[1,2]` records an element shared across diagrams `1` and `2` only once. `[off]` means no diagram view directly references the element. Class members are folded under their owning class. Members displayed as parts in composite structure diagrams add a `Part <name> in <owner>` reference in the relevant diagram group.
- Duplicate names are disambiguated with `#number`. Member prefixes `+`, `-`, `#`, and `~` denote `public`, `private`, `protected`, and `package` visibility respectively. Omitted properties are not inferred.
- In TXT output, consecutive rows sharing the same owner are indented under `in <owner>:`. Compact JSON keeps the owner label flat on each row.
- Association `--` joins `end1` and `end2`. Visibility, navigability, multiplicity, and aggregation are shown beside each end when explicitly set. `->` goes from `source` to `target`.
- Lifelines are assigned short letters. `B>C no=1.1 updateLevelBasedOnScore` means `B` sent a message to `C`. `?` indicates an empty or unresolved name/reference. Messages follow stored view order, which can differ from visual top-to-bottom time order.
- Timing diagrams preserve lifelines, states, time segments, ticks, messages, and explicit time/duration constraints. `x=` values are horizontal diagram coordinates; actual time values come from original ticks and constraints. Intermediate times between ticks are not interpolated.
- In compact JSON, `diagrams` is a list of `[number, type, name]` arrays. `elements` maps membership group keys to arrays of rows, each starting with its element type. Member signatures are strings. `messagesInViewOrder` holds per-diagram message rows containing sender/receiver, optional sequence number and sort, message name, and optional arguments.
- Aggregation and multiplicity on SysML properties are included when explicitly set. SysML requirements pull risk and verification method from structured fields or labeled lines such as `Risk:` and `VerifyMethod:` in documentation.
- Connector endpoints include their owner and are disambiguated with numbers when needed. `drawn` items on use case boundaries and sequence combined fragments reflect scope determined from explicit containment or view geometry. Message row numbers follow the compact output order for that diagram.
- Association qualifiers are recorded on their corresponding association end. State submachines and entry/do/exit activities, object node ordering, and lifeline selectors preserve explicit values.
- Embedded image data and stereotype icon drawing payloads are saved verbatim in `model.assets.json`. The compact output stores only a reference (`asset=model.assets.json#A1`). Empty icons with no other references or views are omitted.
- The compact projection intentionally omits original IDs, general layout coordinates, documentation text, some domain-specific properties, and deep nesting. Use `model.json` when you need full type-specific attributes or exact machine-readable references.

## Legacy AI Markdown (`model.ai.md`)

`model.ai.md` summarizes classifiers, relationships, diagram membership, and sequence messages for LLM consumption. Short `E` identifiers disambiguate duplicate names and are scoped strictly to that file. Classes without diagram views are included. Sequence messages follow collected view order, which may differ from visual time order.

This file is a lossy summary that omits some attributes and visual metadata. Check `model.json` for full attributes, original IDs, and unrepresented data, and keep the original `.mdj` for visual layout. File size differs from token count, which depends on the target model's tokenizer.

## Normalized JSON (`model.json`)

`schema_version` is currently `1`. `elements` is a map keyed by original StarUML element IDs, preserving original property names and values. Nested objects with an `_id` are hoisted into the table and referenced via `{"$ref": "<original-id>"}`. `project` references the root project element. `diagrams` records each diagram's ID, name, type, Markdown path, and ordered views (top-level views plus nested views that reference a different model element) with ID, type, model ID, parent view, and connection endpoints. Elements can be shared across multiple diagrams, and elements not shown in any diagram are preserved.

Select coordinates used for timing or containment interpretation are kept, while general layout coordinates, styling/colors, and redundant subviews are omitted. Exact diagram layouts cannot be reconstructed from `model.json` alone — keep the original `.mdj`.

## Mermaid Coverage

Every diagram gets a `flowchart`-based **Diagram overview**. This applies uniformly across UML, SysML, ERD, BPMN, cloud, flowchart, mindmap, wireframe, and unknown extension diagrams. Each view's model type and name appear as nodes or edges, wired via the view's `head`/`tail` or the model's `source`/`target` and `end1`/`end2`. Top-level views without a model reference are still included. Connections whose endpoints cannot be resolved are shown as nodes with a conversion note.

This generic overview does not reproduce original domain notation. All connections render as generic directed arrows without full directionality, multiplicity, or relationship semantics, and view nesting is not drawn as containment edges. Consult `model.json` for exact relationship types, attributes, and containment. Child views such as labels that share the parent's model reference or lack a model reference are skipped.

In addition to the generic overview, these diagram types also receive a dedicated Mermaid block:

- **Class (`UMLClassDiagram`):** classes, interfaces, enumerations, data types, signals, attributes/operations, associations, generalizations, realizations, dependencies, and association multiplicities. Not all UML attributes or relationship directions are represented.
- **Sequence (`UMLSequenceDiagram`):** lifelines and messages. Messages follow collected view order, which may differ from visual time order. Combined fragments and timing are not rendered.
- **Statechart (`UMLStatechartDiagram`):** states, initial/final pseudostates, and transitions. Nested states, guards, effects, and other pseudostate kinds may be approximated or omitted.

Unsupported elements and out-of-diagram endpoints are listed under **Conversion notes**. Because the overview is built from diagram views, model elements without views and full per-element attributes must be read from JSON.
