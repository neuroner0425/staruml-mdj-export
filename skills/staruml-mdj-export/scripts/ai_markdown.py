"""Compact, deliberately lossy model summary for language-model input."""
def reference(value):
    return value.get('$ref') if isinstance(value, dict) else None


def clean(value):
    return ' '.join(str(value or '').split()).replace('`', "'")


def render_ai_model(model):
    elements = model['elements']
    diagrams = model['diagrams']
    project = elements.get(reference(model['project']), {})
    # Short identifiers disambiguate same-named elements and connect diagram membership.
    aliases = {key: f'E{number}' for number, key in enumerate(elements, 1)}

    def name(key):
        obj = elements.get(key)
        if obj is None:
            return f'[unresolved:{clean(key)}]' if key else '[unspecified]'
        suffix = clean(obj.get('name'))
        return aliases[key] + (f' {suffix}' if suffix else '')

    def item_type(value):
        if isinstance(value, dict) and '$ref' in value:
            return name(value['$ref'])
        return clean(value)

    def doc(obj):
        return f" — {clean(obj['documentation'])}" if obj.get('documentation') else ''

    def params(op):
        args, returns = [], []
        for param_ref in op.get('parameters', []):
            param = elements.get(reference(param_ref), {})
            value = clean(param.get('name')) or '(unnamed)'
            typ = item_type(param.get('type'))
            if typ: value += f': {typ}'
            direction = param.get('direction')
            if direction == 'return':
                returns.append(typ or clean(param.get('name')) or '(unspecified)')
            else:
                if direction and direction != 'in': value = f'{direction} {value}'
                if param.get('defaultValue') not in (None, ''): value += f" = {clean(param['defaultValue'])}"
                args.append(value)
        return ', '.join(args), ', '.join(returns)

    classifiers = {key for key, obj in elements.items() if obj.get('_type') in {
        'UMLClass', 'UMLInterface', 'UMLEnumeration', 'UMLDataType', 'UMLSignal',
        'UMLPrimitiveType', 'SysMLBlock', 'SysMLInterfaceBlock', 'SysMLValueType',
        'SysMLConstraintBlock'} or 'attributes' in obj and 'operations' in obj}
    consumed = set()
    lines = [f"# Model: {clean(project.get('name')) or '(unnamed)'}", '',
             'Compact summary; details and omitted properties are in model.json. '
             'E identifiers are local to this file.']
    if classifiers:
        lines += ['', '## Classifiers']
    for key, obj in elements.items():
        if key not in classifiers: continue
        lines.append(f"\n### {name(key)} [{clean(obj.get('_type'))}]{doc(obj)}")
        for field, heading in [('attributes', 'Attributes'), ('operations', 'Operations')]:
            values = []
            for item in obj.get(field, []):
                mid = reference(item); member = elements.get(mid)
                if not member: continue
                consumed.add(mid)
                visibility = {'public': '+', 'private': '-', 'protected': '#', 'package': '~'}.get(member.get('visibility'), '')
                entry = visibility + (clean(member.get('name')) or '(unnamed)')
                if field == 'operations':
                    args, ret = params(member)
                    consumed.update(reference(p) for p in member.get('parameters', []) if reference(p))
                    entry += f'({args})' + (f': {ret}' if ret else '')
                else:
                    typ = item_type(member.get('type'))
                    if typ: entry += f': {typ}'
                    if member.get('multiplicity'): entry += f" [{clean(member['multiplicity'])}]"
                    if member.get('defaultValue') not in (None, ''): entry += f" = {clean(member['defaultValue'])}"
                entry += doc(member)
                values.append(entry)
            if values: lines.append(f'- {heading}: ' + '; '.join(values))

    relationship_rows = []
    relationship_ids = set()
    for key, obj in elements.items():
        end1, end2 = (elements.get(reference(obj.get(field)), {}) for field in ('end1', 'end2'))
        src, dst = reference(obj.get('source')), reference(obj.get('target'))
        if end1 or end2:
            src, dst = reference(end1.get('reference')), reference(end2.get('reference'))
            consumed.update(reference(obj.get(field)) for field in ('end1', 'end2') if reference(obj.get(field)))
        if obj.get('_type') == 'UMLMessage' or not (src or dst): continue
        extras = []
        for num, end in enumerate((end1, end2), 1):
            parts = [f'{field}={clean(end[field])}' for field in ('name', 'multiplicity', 'cardinality', 'aggregation', 'navigable') if end.get(field) not in (None, '')]
            if parts: extras.append(f"end{num}({', '.join(parts)})")
        relname = clean(obj.get('name'))
        extra = '; '.join(extras)
        relationship_rows.append(f"- {aliases[key]} {clean(obj.get('_type'))}: {name(src)} → {name(dst)}" + (f' | {relname}' if relname else '') + (f' | {extra}' if extra else '') + doc(obj))
        consumed.add(key)
        relationship_ids.add(key)
    if relationship_rows: lines += ['', '## Relationships', *relationship_rows]

    lines += ['', '## Diagrams']
    sequence_rows = []
    consumed_messages = set()
    for diagram in diagrams:
        ids = list(dict.fromkeys(v.get('model') for v in diagram['views'] if v.get('model') in elements))
        visible = [i for i in ids if i != diagram['id'] and elements[i].get('_type') != 'UMLMessage'
                   and (i in classifiers or i in relationship_ids or i not in consumed)]
        lines.append(f"- {aliases.get(diagram['id'], '?')} {clean(diagram['name']) or '(unnamed)'} [{diagram['type']}]: " + (', '.join(aliases[i] for i in visible) or '(no summarized elements)'))
        if diagram['type'] == 'UMLSequenceDiagram':
            messages = [i for i in ids if elements[i].get('_type') == 'UMLMessage']
            if messages:
                sequence_rows += ['', f"### {aliases.get(diagram['id'], '?')} {clean(diagram['name']) or '(unnamed)'}"]
                for mid in messages:
                    message = elements[mid]
                    sort = clean(message.get('messageSort'))
                    sequence_rows.append(f"- {aliases[mid]} {name(reference(message.get('source')))} → {name(reference(message.get('target')))}: {clean(message.get('name')) or '(unnamed)'}" + (f' [{sort}]' if sort else '') + doc(message))
                    consumed_messages.add(mid)
    if sequence_rows:
        lines += ['', '## Sequence messages', 'Order follows collected diagram views, which can differ from visual time order.', *sequence_rows]
    consumed.update(consumed_messages)
    consumed.update(classifiers)
    consumed.update(d['id'] for d in diagrams)
    consumed.add(reference(model['project']))
    other = []
    for key, obj in elements.items():
        if key in consumed: continue
        kind = obj.get('_type', '')
        if kind in ('UMLModel', 'UMLPackage', 'UMLCollaboration', 'UMLInteraction') and not obj.get('documentation'):
            continue
        details = []
        for field in ('type', 'source', 'target', 'represent', 'kind', 'messageSort', 'text'):
            if obj.get(field) not in (None, ''):
                details.append(f'{field}={item_type(obj[field])}')
        other.append(f"- {name(key)} [{clean(kind)}]" + (f" | {'; '.join(details)}" if details else '') + doc(obj))
    if other: lines += ['', '## Other model elements', *other]
    return '\n'.join(lines) + '\n'
