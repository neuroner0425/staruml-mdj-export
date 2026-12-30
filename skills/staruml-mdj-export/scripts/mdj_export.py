#!/usr/bin/env python3
"""Convert StarUML MDJ projects to a normalized model and Mermaid documents."""
import argparse
import html
import json
import re
import sys
from pathlib import Path

if __package__:
    from .ai_markdown import render_ai_model
    from .compact_model import compact, as_text, as_json
else:
    from ai_markdown import render_ai_model
    from compact_model import compact, as_text, as_json


def is_view(obj):
    return isinstance(obj, dict) and (obj.get('_type', '').endswith('View') or obj.get('_type') == 'LabelView')


def ref(value):
    return value.get('$ref') if isinstance(value, dict) else None


def normalize(project):
    elements, diagrams = {}, []

    def value(item):
        if isinstance(item, list):
            return [value(x) for x in item if not is_view(x)]
        if isinstance(item, dict):
            if '$ref' in item:
                return {'$ref': item['$ref']}
            if item.get('_id') and item.get('_type'):
                visit(item)
                return {'$ref': item['_id']}
            return {k: value(v) for k, v in item.items() if not is_view(v)}
        return item

    def visit(obj):
        eid = obj.get('_id')
        if not eid or eid in elements:
            return
        elements[eid] = {}  # reserve before traversing nested objects
        record = {}
        for k, v in obj.items():
            if k == 'ownedViews':
                continue
            record[k] = value(v)
        elements[eid] = record
        if obj.get('_type', '').endswith('Diagram'):
            views = []
            def collect_view(view, parent=None, parent_model=None, top=False):
                model_id = ref(view.get('model'))
                include = top or (model_id and model_id != parent_model)
                current_parent = parent
                if include:
                    record_view = {'id': view.get('_id'), 'type': view.get('_type'),
                                  'model': model_id, 'tail': ref(view.get('tail')),
                                  'head': ref(view.get('head')), 'text': view.get('text', ''),
                                  'parent_view': parent}
                    if obj.get('_type') == 'UMLTimingDiagram':
                        record_view.update({k: view[k] for k in ('left', 'width', 'points') if k in view})
                    if view.get('containerView'):
                        record_view['container'] = ref(view['containerView'])
                    kind = record_view['type']
                    if kind in ('UMLUseCaseView', 'UMLUseCaseSubjectView', 'UMLCombinedFragmentView'):
                        record_view.update({k: view[k] for k in ('left', 'top', 'width', 'height') if k in view})
                    if kind in ('UMLSeqMessageView', 'FreelineEdgeView'):
                        record_view.update({k: view[k] for k in ('points', 'lineStyle', 'headEndStyle', 'tailEndStyle')
                                            if k in view and (kind == 'FreelineEdgeView' or k == 'points')})
                    if kind == 'ImageView' and view.get('imageData'):
                        record_view['imageData'] = view['imageData']
                    views.append(record_view)
                    current_parent = view.get('_id')
                for child in view.get('subViews', []):
                    if isinstance(child, dict):
                        collect_view(child, current_parent, model_id or parent_model)
            for view in obj.get('ownedViews', []):
                collect_view(view, top=True)
            diagrams.append({'id': eid, 'name': obj.get('name', ''),
                             'type': obj['_type'], 'views': views})

    visit(project)
    return {'schema_version': 1, 'project': {'$ref': project.get('_id')},
            'elements': elements, 'diagrams': diagrams}


def label(s):
    return str(s or '').replace('\\', '\\\\').replace('"', "'").replace('\n', ' ').replace('\r', ' ')


def text(s):
    return str(s or '').replace('\n', ' ').replace('\r', ' ').replace('`', "'")


def graph_overview(model, diagram):
    """Represent every top-level view, including unknown extensions, as a graph."""
    elements = model['elements']
    views = diagram['views']
    aliases = {v['id']: f'V{n}' for n, v in enumerate(views, 1) if v.get('id')}
    model_views = {}
    for view in views:
        if view.get('model') and view.get('id'):
            model_views.setdefault(view['model'], view['id'])
    rows = ['flowchart TD']
    edges = []
    notes = []
    for view in views:
        vid = view.get('id')
        if not vid:
            notes.append('A view without an ID could not be displayed.')
            continue
        obj = elements.get(view.get('model'), {})
        kind = obj.get('_type') or view.get('type') or 'View'
        name = obj.get('name') or view.get('text') or '(unnamed)'
        tail, head = view.get('tail'), view.get('head')
        source, target = ref(obj.get('source')), ref(obj.get('target'))
        if not (source and target):
            end1 = elements.get(ref(obj.get('end1')), {})
            end2 = elements.get(ref(obj.get('end2')), {})
            source, target = ref(end1.get('reference')), ref(end2.get('reference'))
        tail = tail if tail in aliases else model_views.get(source)
        head = head if head in aliases else model_views.get(target)
        if tail in aliases and head in aliases:
            caption = html.escape(text(kind + ': ' + (obj.get('name') or '')), quote=True).replace('|', '&#124;')
            edges.append(f'    {aliases[tail]} -->|"{caption}"| {aliases[head]}')
        else:
            caption = html.escape(text(kind + ': ' + str(name)), quote=True).replace('|', '&#124;')
            rows.append(f'    {aliases[vid]}["{caption}"]')
            if source or target or view.get('head') or view.get('tail'):
                notes.append(f"A connection has an endpoint outside this diagram: {kind} ({name}). It is shown as a node.")
    rows.extend(edges)
    if any(v.get('parent_view') for v in views):
        notes.append('Nested views are shown as separate nodes; containment is recorded in model.json.')
    return rows, list(dict.fromkeys(notes))


def state_diagram(model, ids):
    elements = model['elements']
    node_types = {'UMLState', 'UMLPseudostate', 'UMLFinalState'}
    nodes = [i for i in ids if elements[i].get('_type') in node_types]
    aliases = {i: f'S{n}' for n, i in enumerate(nodes, 1)}
    lines = ['stateDiagram-v2']
    warnings = []
    for i in nodes:
        obj = elements[i]
        if obj['_type'] == 'UMLState':
            lines.append(f'    state "{label(obj.get("name") or "(unnamed)")}" as {aliases[i]}')
        elif obj['_type'] == 'UMLPseudostate' and obj.get('kind', 'initial') != 'initial':
            lines.append(f'    state "{label(obj.get("name") or obj.get("kind"))}" as {aliases[i]}')
            warnings.append('Non-initial pseudostates are approximated as states.')
    for i in ids:
        obj = elements[i]
        if obj.get('_type') != 'UMLTransition':
            continue
        source, target = ref(obj.get('source')), ref(obj.get('target'))
        if source not in aliases or target not in aliases:
            warnings.append('A transition endpoint is outside this diagram; see the overview.')
            continue
        def endpoint(key):
            item = elements[key]
            if item['_type'] == 'UMLFinalState' or (item['_type'] == 'UMLPseudostate' and item.get('kind', 'initial') == 'initial'):
                return '[*]'
            return aliases[key]
        row = f'    {endpoint(source)} --> {endpoint(target)}'
        if obj.get('name'): row += ': ' + text(obj['name'])
        lines.append(row)
    warnings.append('State nesting, guards, effects, and pseudostate kinds may require consulting model.json.')
    return lines, warnings


def render(model, diagram):
    elements = model['elements']
    views = diagram['views']
    ids = list(dict.fromkeys(v['model'] for v in views if v['model'] in elements))
    warnings = []
    missing = [v for v in views if v['model'] and v['model'] not in elements]
    if missing:
        warnings.append(f"{len(missing)} view(s) reference missing model elements.")
    type_ = diagram['type']
    lines = []
    if type_ == 'UMLClassDiagram':
        lines = ['classDiagram']
        class_types = {'UMLClass', 'UMLInterface', 'UMLEnumeration', 'UMLDataType', 'UMLSignal'}
        nodes = [i for i in ids if elements[i].get('_type') in class_types]
        aliases = {i: f'C{n}' for n, i in enumerate(nodes, 1)}
        for i in nodes:
            obj = elements[i]
            lines.append(f'    class {aliases[i]}["{label(obj.get("name") or "(unnamed)")}"]')
            if obj['_type'] != 'UMLClass':
                lines.append(f'    <<{obj["_type"][3:]}>> {aliases[i]}')
            for field in ('attributes', 'operations'):
                for item in obj.get(field, []):
                    member = elements.get(ref(item), {})
                    name = text(member.get('name'))
                    if not name:
                        continue
                    vis = {'public': '+', 'private': '-', 'protected': '#', 'package': '~'}.get(member.get('visibility'), '+')
                    typ = member.get('type', '')
                    if isinstance(typ, dict): typ = elements.get(ref(typ), {}).get('name', '')
                    if field == 'operations':
                        params = []
                        for p in member.get('parameters', []):
                            param = elements.get(ref(p), {})
                            if param.get('direction') == 'return':
                                typ = param.get('type', '')
                                if isinstance(typ, dict): typ = elements.get(ref(typ), {}).get('name', '')
                            else:
                                pt = param.get('type', '')
                                if isinstance(pt, dict): pt = elements.get(ref(pt), {}).get('name', '')
                                params.append(' '.join(filter(None, [text(pt), text(param.get('name'))])))
                        signature = f'{name}({", ".join(params)})' + (f' {text(typ)}' if typ else '')
                    else:
                        signature = (f'{text(typ)} ' if typ else '') + name
                    lines.append(f'    {aliases[i]} : {vis}{signature}')
        relation_types = {'UMLAssociation', 'UMLGeneralization', 'UMLRealization', 'UMLDependency'}
        for i in ids:
            obj = elements[i]; kind = obj.get('_type')
            if kind not in relation_types:
                parent_id = ref(obj.get('_parent'))
                # Member and association-end subviews are already rendered by their owner.
                represented_member = kind in {'UMLAttribute', 'UMLOperation'} and parent_id in nodes
                represented_end = kind == 'UMLAssociationEnd' and parent_id in ids
                if i not in nodes and not represented_member and not represented_end:
                    warnings.append(f'Unsupported element: {kind} ({obj.get("name", "") or i}).')
                continue
            if kind == 'UMLAssociation':
                a, b = (elements.get(ref(obj.get(k)), {}) for k in ('end1', 'end2'))
                src, dst = ref(a.get('reference')), ref(b.get('reference'))
                ag1, ag2 = a.get('aggregation'), b.get('aggregation')
                arrow = ('*' if ag1 == 'composite' else 'o' if ag1 == 'shared' else '') + '--' + ('*' if ag2 == 'composite' else 'o' if ag2 == 'shared' else '')
                m1, m2 = a.get('multiplicity', ''), b.get('multiplicity', '')
            else:
                src, dst = ref(obj.get('source')), ref(obj.get('target'))
                arrow = {'UMLGeneralization': '--|>', 'UMLRealization': '..|>', 'UMLDependency': '..>'}[kind]
                m1 = m2 = ''
            if src not in aliases or dst not in aliases:
                warnings.append(f'Relationship {obj.get("name") or i} has an endpoint outside this diagram; omitted from Mermaid.')
                continue
            line = f'    {aliases[src]}' + (f' "{label(m1)}"' if m1 else '') + f' {arrow} ' + (f'"{label(m2)}" ' if m2 else '') + aliases[dst]
            if obj.get('name'): line += f' : {text(obj["name"])}'
            lines.append(line)
    elif type_ == 'UMLSequenceDiagram':
        lines = ['sequenceDiagram']
        lifelines = [i for i in ids if elements[i].get('_type') == 'UMLLifeline']
        aliases = {i: f'P{n}' for n, i in enumerate(lifelines, 1)}
        for i in lifelines:
            lines.append(f'    participant {aliases[i]} as {text(elements[i].get("name") or "(unnamed)")}')
        for i in ids:
            obj = elements[i]; kind = obj.get('_type')
            if kind == 'UMLLifeline' or i == diagram['id']: continue
            if kind != 'UMLMessage':
                warnings.append(f'Unsupported element: {kind} ({obj.get("name", "") or i}).'); continue
            src, dst = ref(obj.get('source')), ref(obj.get('target'))
            if src not in aliases or dst not in aliases:
                warnings.append(f'Message {obj.get("name") or i} has an endpoint outside this diagram; omitted from Mermaid.'); continue
            sort = obj.get('messageSort', 'synchCall')
            arrow = {'synchCall': '->>', 'asynchCall': '->>', 'asynchSignal': '->>', 'reply': '-->>'}.get(sort)
            if not arrow:
                warnings.append(f'Message sort {sort} is approximated as a synchronous call.'); arrow = '->>'
            lines.append(f'    {aliases[src]}{arrow}{aliases[dst]}: {text(obj.get("name"))}')
        warnings.append('Message order follows the order of collected diagram views; combined fragments and timing are not rendered.')
    elif type_ == 'UMLStatechartDiagram':
        lines, state_warnings = state_diagram(model, ids)
        warnings.extend(state_warnings)
    else:
        warnings.append(f'{type_} is represented by the generic diagram overview; its UML or domain-specific notation is approximated.')
    if any(not v['model'] for v in views):
        warnings.append('Some diagram views have no model reference and are not rendered.')
    if len(lines) == 1:
        lines = []
        warnings.append('No elements supported by the specialized Mermaid representation were found.')
    heading = text(diagram['name']) or '(unnamed)'
    result = f'# {heading}\n\n- Type: `{type_}`\n- ID: `{diagram["id"]}`\n'
    if lines: result += '\n```mermaid\n' + '\n'.join(lines) + '\n```\n'
    overview, graph_warnings = graph_overview(model, diagram)
    warnings.extend(graph_warnings)
    if len(overview) == 1:
        overview.append('    EMPTY["No visible elements"]')
    if overview:
        result += '\n## Diagram overview\n\n```mermaid\n' + '\n'.join(overview) + '\n```\n'
        warnings.append('The overview uses generic directed connectors for visual membership, not full relationship semantics. See model.json for details.')
    if warnings: result += '\n## Conversion notes\n\n' + ''.join(f'- {w}\n' for w in dict.fromkeys(warnings))
    return result


def convert(source, output, mode="all"):
    with source.open(encoding='utf-8-sig') as f:
        project = json.load(f)
    if not isinstance(project, dict) or project.get('_type') != 'Project' or not project.get('_id'):
        raise ValueError('Input must be a StarUML Project with an _id.')
    model = normalize(project)
    output.mkdir(parents=True, exist_ok=True)
    assets = {}
    data = compact(model, assets)
    if assets:
        (output / 'model.assets.json').write_text(as_json(assets), encoding='utf-8')
    if mode in ('all', 'text'):
        (output / 'model.ai.txt').write_text(as_text(data), encoding='utf-8')
    if mode in ('all', 'json'):
        (output / 'model.compact.json').write_text(as_json(data), encoding='utf-8')
    if mode != 'all':
        return len(model['diagrams'])
    diagram_dir = output / 'diagrams'
    diagram_dir.mkdir(exist_ok=True)
    names = []
    for n, diagram in enumerate(model['diagrams'], 1):
        slug = re.sub(r'[^\w-]+', '-', diagram['name'].strip(), flags=re.UNICODE).strip('-_')[:60] or 'diagram'
        filename = f'{n:02d}-{slug}.md'
        diagram['markdown'] = 'diagrams/' + filename
        names.append((diagram_dir / filename, render(model, diagram)))
    (output / 'model.json').write_text(json.dumps(model, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (output / 'model.ai.md').write_text(render_ai_model(model), encoding='utf-8')
    for path, content in names:
        path.write_text(content, encoding='utf-8')
    return len(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='StarUML .mdj file')
    parser.add_argument('-o', '--output', type=Path, required=True, help='output directory')
    parser.add_argument('--mode', choices=['all','text','json'], default='all',
                        help='all outputs (default), compact text only, or compact JSON only')
    args = parser.parse_args()
    try:
        count = convert(args.input, args.output, args.mode)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    print(f'Converted {count} diagram(s) to {args.output}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
