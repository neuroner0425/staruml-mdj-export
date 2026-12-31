# Official StarUML UML Sample Comparison

The table below captures the initial audit. Post-fix verification results appear at the end of this document.

28 diagrams and 754 top-level views from the official StarUML v8 UML sample were read via StarUML MCP (ID, type, model reference, and connection endpoints). All matched the saved `.mdj` file. The diagram list, representative model metadata, and view properties in the converted compact TXT and JSON outputs were compared against the source. Numbers match the diagram index in the compact output.

| # | Diagram | Confirmed in Compact Output | Missing or Ambiguous in Initial Audit |
|---:|---|---|---|
| 1 | Abstract Factory Design Pattern | Classes, interfaces, operations, realizations, dependencies | No representative structural difference in this audit |
| 2 | Library Domain Model | Classes, enumerations, association multiplicities | Property ID marker, hyperlink target |
| 3 | StandardProfileL2 | Stereotypes, metaclasses, extensions, generalizations | Stereotype icon |
| 4 | Robustness Stereotypes | Stereotypes and metaclass extensions | Stereotype icon |
| 5 | StandardProfileL3 | Stereotypes and metaclass extensions | Stereotype icon |
| 6 | Android Camera Implementation Classes | Classes, interfaces, signatures, generalizations, realizations | No representative structural difference in this audit |
| 7 | UML Property | Class properties, associations, object slot names | Property ID marker, slot values, object classifier |
| 8 | UML Operation | Operations and parameters | Query flag (`isQuery`) |
| 9 | Advanced Elements | Actions, pins, control/object flows | Parallel mode on expansion region, exception handler body reference |
| 10 | Multi-Layered Web Architecture | Package hierarchy and dependencies | No representative structural difference in this audit |
| 11 | Apache Tomcat 7 Server | Parts and connectors | Unnamed parts appeared as `Attribute`, making endpoints ambiguous |
| 12 | Observer Pattern | Collaborations, interfaces, parts, associations | No representative structural difference in this audit |
| 13 | Use Case Model | Actors, use cases, includes, generalizations | Which use cases lie inside a system boundary |
| 14 | Domain Model | Classes, enumeration literals, associations | Some property ID markers |
| 15 | Components | Components, ports, interfaces, connectors | Distinct port links appeared as `Connector Port -- Port`, making endpoints ambiguous |
| 16 | Login Controller | Objects, slot names, links | Object classifier and slot values |
| 17 | Online Bookshop | Lifelines, connectors, messages | Message guard and referenced connector |
| 18 | submit_comments | Lifelines, messages, operand guards | Combined fragment operator, covered messages, interaction use target |
| 19 | Ticket Vending Machine | Actions, decisions, control/object flows, guards | Swimlane membership for actions |
| 20 | Electronic Prescriptions | Actions, pins, control/object flows | Swimlane membership for actions |
| 21 | Bank ATM Design Model | Parts, ports, connectors | Disambiguation for unnamed part/port endpoints |
| 22 | Bank ATM State Model | States, pseudostates, transition endpoints | 10 transition triggers and 3 transition effects |
| 23 | Website Timing | 4 lifelines, 11 states, 17 segments, 7 ticks, 6 messages, 4 time/duration constraints | Matches MCP audit |
| 24 | Submit Comments | Actions, control flows, decision guards | Interaction use target and connector role |
| 25 | Post Comments | Lifelines, messages, duration constraint name | Duration constraint bounds (`1s..4s`) |
| 26 | Information Flows | 4 information items and 5 flow endpoints | 5 `conveyed` references on flows |
| 27 | Book Club Web Application | Nodes, stereotypes, communication paths | No representative structural difference in this audit |
| 28 | Annotations on Diagram | Text annotations and presence of image/lines | Image payload and freeline geometry |

The highest-priority gaps were connector endpoints, state transition triggers and effects, swimlane membership, message guards and fragment ranges, conveyed items on information flows, and duration constraints on sequence diagrams — all of which change link targets, behavioral conditions, or timing meaning. Icons, images, and freeline geometry matter when visual fidelity is required.

## Post-Fix Verification

- All 28 diagrams and 754 top-level views from StarUML MCP matched the saved source. Names and types of all 28 diagrams were confirmed in both compact TXT and compact JSON.
- Checked 25 connector endpoints against source references, 8 swimlane memberships, 10 state transition triggers, 3 effects, and 5 `conveyed` references.
- Confirmed communication message guards and connectors, sequence fragment operators and drawn ranges, interaction use targets, and the `1s..4s` duration constraint. Re-verified all 17 segments and HTTP request time constraints in the timing diagram.
- Confirmed property ID markers, `isQuery` flags, hyperlink URLs, object classifiers and slot values, parallel expansion regions, exception handler bodies, and use case boundaries appear in compact output.
- Embedded annotation image data matches the original payload verbatim in `model.assets.json`, and coordinates/styles for all 3 freeline edges are preserved. Because stereotype icon payloads in the official sample were empty, non-empty icon preservation is covered by dedicated unit tests.
- When use case boundaries or fragment coverage are not stored as explicit model references, membership is inferred from view geometry and labeled `drawn`.

## Token Benchmark After Compact Output Improvements

The table below measures full output files using `o200k_base`. The official sample contains 28 diagrams in a single `.mdj` file; the 5 assignment originals contain 7 diagrams total.

| Input | TXT Before | TXT After | Compact JSON Before | Compact JSON After |
|---|---:|---:|---:|---:|
| Assignment 1 (before) | 513 | 513 | 583 | 583 |
| Assignment 1 (after) | 1,563 | 1,563 | 1,813 | 1,813 |
| Assignment 2 (after) | 1,320 | 1,319 | 1,571 | 1,571 |
| Assignment 2 (before) | 1,878 | 1,878 | 2,041 | 2,041 |
| Assignment 2 (sequence) | 1,437 | 1,437 | 1,737 | 1,737 |
| Assignment total | 6,711 | 6,710 | 7,745 | 7,745 |
| Official sample | 12,761 | 11,477 | 16,451 | 16,184 |

- Verified the diagram list against source files and compared summary rows and message order. Expanding TXT owner-indentation groups matches compact JSON rows and order. Normalized JSON, legacy AI Markdown, and Mermaid outputs remain unchanged from before the optimization.
- In the official sample, confirmed 1 entry and 1 exit activity on states, 2 submachine references, 4 qualifiers across 3 association ends, 4 FIFO ordering properties, and 1 lifeline selector. `doActivities` are verified by unit tests.
- Omitted standalone rows for 33 empty icons. All 3 icons with drawing payloads link from their stereotype to `model.assets.json`, and 1 embedded image is preserved verbatim.
- This verification covers the audited fields and previously emitted data. See [output-formats.md](output-formats.md) for the full preservation scope.
