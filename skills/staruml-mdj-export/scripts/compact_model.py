"""A compact semantic projection shared by the text and JSON exports."""
import json
import re
from collections import Counter, defaultdict
from itertools import groupby
from string import ascii_uppercase


def ref(v):
    return v.get('$ref') if isinstance(v, dict) else None


class ParentLabel(str):
    """Mark an ownership label for grouping in text while keeping JSON rows flat."""


def timing_rows(views, elements, val, clean):
    """Extract the time axis and references that StarUML stores in views."""
    by_id = {v['id']: v for v in views if v['id']}

    def model_for(v):
        return elements.get(v.get('model'), {})

    def model_at(view_id):
        view = by_id.get(view_id, {})
        key = view.get('model')
        return val({'$ref': key}) if key else ''

    def extent(view):
        left, width = view.get('left'), view.get('width')
        if not isinstance(left, (int, float)):
            return '?'
        if isinstance(width, (int, float)):
            return f'{left}..{left + width}'
        return f'{left}..?'

    def name(view):
        return model_at(view['id']) or clean(view.get('text') or '?')

    def at_x(view):
        points = view.get('points') or ''
        if not points:
            return ''
        first, last = points.split(';')[0], points.split(';')[-1]
        if ':' not in first or ':' not in last:
            return ''
        return 'x=' + first.split(':')[0] + '->' + last.split(':')[0]

    rows = []
    by_type = defaultdict(list)
    for view in views:
        by_type[view['type']].append(view)
    for view in by_type['UMLTimingLifelineView']:
        model = model_for(view)
        role = elements.get(ref(model.get('represent')), {})
        row = ['Timing lifeline', name(view)]
        if role.get('type'):
            row.append('type=' + val(role['type']))
        if model.get('isMultiInstance'):
            row.append('multi-instance')
        rows.append(row)
    for view in by_type['UMLTimeTickView']:
        rows.append(['Tick', 'x=' + extent(view).split('..')[0], clean(view.get('text') or '')])
    for view in by_type['UMLTimingStateView']:
        owner = model_at(view.get('container') or view.get('parent_view'))
        row = ['Timing state', name(view)]
        if owner:
            row += ['on', owner]
        specification = model_for(view).get('specification')
        if specification:
            row.append('condition=' + val(specification))
        rows.append(row)
    segments = sorted(by_type['UMLTimeSegmentView'], key=lambda v: v.get('left', float('inf')))
    for view in segments:
        model = model_for(view)
        owner = val(model.get('covered'))
        state = val(model.get('invariant')) or model_at(view.get('container') or view.get('parent_view'))
        rows.append(['Time segment', name(view), owner or '?', state or '?', 'x=' + extent(view)])
    for view in by_type['UMLTimingMessageView']:
        model = model_for(view)
        tail = model_at(view.get('tail')) or val(model.get('source')) or '?'
        head = model_at(view.get('head')) or val(model.get('target')) or '?'
        rows.append(['Timing message', tail, '->', head, clean(model.get('messageSort') or ''),
                     clean(model.get('name') or '?'), at_x(view)])
    attached = defaultdict(list)
    for link in by_type['UMLTimeConstraintLinkView']:
        for endpoint in ('tail', 'head'):
            target = by_id.get(link.get(endpoint), {})
            if target.get('model') and target['model'] != link['model']:
                target_name = model_at(target['id'])
                if target_name not in attached[link['model']]:
                    attached[link['model']].append(target_name)
    for kind, label in [('UMLTimeConstraintView', 'Time constraint'),
                        ('UMLDurationConstraintView', 'Duration constraint')]:
        for view in by_type[kind]:
            model = model_for(view)
            bounds = [val(model.get(field)) for field in ('min', 'max')]
            interval = '..'.join(v or '?' for v in bounds) if any(bounds) else clean(view.get('text') or '?')
            row = [label, name(view), interval]
            if attached.get(view['model']):
                row += ['on', ', '.join(attached[view['model']])]
            if kind == 'UMLDurationConstraintView' and 'left' in view:
                row += ['x=' + extent(view)]
            rows.append(row)
    if rows:
        return [['Timing axis', 'x=diagram coordinates; tick labels and constraint bounds carry time units']] + [
            [field for field in row if field] for row in rows]
    return []


def compact(model, assets=None):
    elements = model['elements']
    diagrams = model['diagrams']
    groups = defaultdict(list)
    membership = defaultdict(list)
    for n, d in enumerate(diagrams, 1):
        for key in dict.fromkeys(v['model'] for v in d['views'] if v['model']):
            membership[key].append(str(n))

    def clean(v):
        return str(v).strip().replace('\n', r'\n').replace('\r', r'\r')

    def title(o):
        return clean(o.get('name') or '') or o['_type'].removeprefix('UML')

    def is_relationship(obj):
        return ('end1' in obj or 'end2' in obj or 'source' in obj
                or ('target' in obj and obj['_type'] != 'UMLAction'))

    folded = {ref(x) for o in elements.values() for f in ('attributes','operations','parameters','columns','literals')
              for x in (o.get(f) or []) if ref(x)}
    folded.update(ref(o.get(k)) for o in elements.values() for k in ('end1','end2'))
    # Inline qualifiers at their association end and icons at their stereotype.
    # Keep a separate row when a view or another model field also uses the object.
    inline_owners = defaultdict(set)
    for key, obj in elements.items():
        if obj['_type'] == 'UMLAssociationEnd':
            for qualifier in obj.get('qualifiers', []):
                inline_owners[ref(qualifier)].add((key, 'qualifiers'))
        if obj['_type'] == 'UMLStereotype' and ref(obj.get('icon')):
            inline_owners[ref(obj['icon'])].add((key, 'icon'))

    def references(value):
        if ref(value):
            yield ref(value)
        elif isinstance(value, (dict, list)):
            for child in (value.values() if isinstance(value, dict) else value):
                yield from references(child)

    inline_only = {key for key in inline_owners if key and not membership[key]}
    for owner, obj in elements.items():
        for field, value in obj.items():
            for key in references(value):
                if key in inline_only and (owner, field) not in inline_owners[key]:
                    inline_only.remove(key)

    named_nodes = {k:o for k,o in elements.items() if k not in folded and not o['_type'].endswith('Diagram')
                   and o['_type'] not in ('Project','UMLMessage') and not is_relationship(o)}
    nodes = {key: obj for key, obj in named_nodes.items() if key not in inline_only}
    counts = Counter(map(title, named_nodes.values()))
    names = {}
    reserved = set(counts)
    for i,(key,o) in enumerate(named_nodes.items(),1):
        value = title(o)
        if counts[value] > 1:
            value += f'#{i}'
            while value in reserved:
                value += '#'
        names[key] = value
        reserved.add(value)

    endpoint_ids = {ref(o.get('reference')) for o in elements.values() if o.get('reference')}
    endpoint_names = {}
    endpoint_counts = Counter()
    for key, obj in elements.items():
        if key in endpoint_ids and key in folded:
            owner = names.get(ref(obj.get('_parent')))
            endpoint_names[key] = f'{owner}.{title(obj)}' if owner else title(obj)
            endpoint_counts[endpoint_names[key]] += 1
    referenced_connectors = {ref(o.get('connector')) for o in elements.values()
                             if o['_type'] == 'UMLMessage'}
    for index, (key, obj) in enumerate(elements.items(), 1):
        if key in endpoint_names:
            value = endpoint_names[key]
            while endpoint_counts[value] > 1 or value in reserved:
                value += f'#{index}'
            names[key] = value
            reserved.add(value)
        if key in referenced_connectors:
            value = f'{title(obj)}#{index}'
            while value in reserved:
                value += '#'
            names[key] = value
            reserved.add(value)

    def val(v):
        if isinstance(v, list):
            return ', '.join(val(item) for item in v)
        key = ref(v)
        if key:
            return names.get(key) or (title(elements[key]) if key in elements else '?')
        return clean(v) if v is not None else ''

    def extra(o, fields):
        items = [f'{k}={val(o[k])}' for k in fields if o.get(k) not in (None,'',[])]
        return '[' + ','.join(items) + ']' if items else ''

    def member(o):
        vis = {'public':'+','private':'-','protected':'#','package':'~'}.get(o.get('visibility'),'')
        s = vis + clean(o.get('name') or '')
        typ = val(o.get('type'))
        if o.get('_type') == 'UMLOperation':
            args = []
            for p in o.get('parameters', []):
                param = elements.get(ref(p), {})
                direction = param.get('direction','in')
                if direction == 'return':
                    typ = val(param.get('type')) or val(param.get('name'))
                else:
                    args.append(('' if direction == 'in' else direction+' ') + member(param))
            signature = '(' + ','.join(args) + ')'
            if not s.endswith(')') or (args and not s.replace(' ', '').endswith(signature.replace(' ', ''))):
                s += signature
        if typ:
            s += (':' if s else '') + typ
        if o.get('multiplicity'):
            s += '[' + val(o['multiplicity']) + ']'
        if o.get('defaultValue') not in (None,''):
            s += '=' + val(o['defaultValue'])
        return (s or '?') + extra(o, ('aggregation','isStatic','isAbstract','isReadOnly',
                                       'primaryKey','foreignKey','unique','nullable',
                                       'isID','isQuery','isOrdered','isUnique'))

    def scope(key):
        return ','.join(membership[key]) or 'off'

    def end(v):
        e = elements.get(ref(v), {})
        if e.get('qualifiers'):
            qualifiers = [member(elements.get(ref(q), {})) for q in e['qualifiers']]
            e = {**e, 'qualifiers': ';'.join(qualifiers)}
        return (val(e.get('reference')) or '?') + extra(
            e, ('name','multiplicity','cardinality','aggregation','navigable','visibility','isOrdered','isUnique',
                'qualifiers'))

    payloads = assets if assets is not None else {}

    def asset_row(payload):
        key = f'A{len(payloads) + 1}'
        payloads[key] = payload
        return f'asset=model.assets.json#{key}'

    def requirement_details(o):
        # StarUML can store these values in labeled documentation lines.
        reported = {}
        for line in (o.get('documentation') or '').splitlines():
            label, separator, value = line.strip().partition(':')
            if separator and value.strip():
                reported.setdefault(re.sub(r'[\s_-]+', '', label.lower()), value.strip())
        return {
            'risk': o.get('risk') or reported.get('risk'),
            'verifyMethod': (o.get('verifyMethod') or o.get('verificationMethod')
                             or reported.get('verifymethod') or reported.get('verificationmethod')),
        }

    project = elements[ref(model['project'])]
    data = {}
    if project.get('name') and project['name'] != 'Untitled':
        data['project'] = title(project)
    data['diagrams'] = [[n,d['type'].removeprefix('UML').removesuffix('Diagram'),clean(d['name'])]
                        for n,d in enumerate(diagrams,1)]
    single_interaction = sum(x['_type']=='UMLInteraction' for x in nodes.values()) == 1
    multiple_models = sum(x['_type']=='UMLModel' for x in nodes.values()) > 1
    for key,o in nodes.items():
        kind = o['_type'].removeprefix('UML')
        parent = ref(o.get('_parent'))
        row = [kind, names[key]]
        if kind == 'Lifeline' and single_interaction and elements.get(parent,{}).get('_type') == 'UMLInteraction':
            parent = None
        if parent in names and (elements[parent]['_type'] != 'UMLModel' or multiple_models):
            row.append(ParentLabel('in ' + names[parent]))
        fields = ('kind','stereotype','isAbstract','type','id','text','represent','guard')
        if kind == 'SysMLProperty':
            fields += ('aggregation', 'multiplicity')
        if kind == 'SysMLRequirement':
            o = {**o, **requirement_details(o)}
            fields += ('risk', 'verifyMethod')
        fields += {
            'Hyperlink': ('url', 'reference'),
            'Object': ('classifier', 'value'),
            'Slot': ('value', 'visibility', 'definingFeature'),
            'ExpansionRegion': ('mode', 'inputs', 'outputs'),
            'Action': ('target',),
            'ActivityPartition': ('nodes',),
            'CombinedFragment': ('interactionOperator', 'operands'),
            'InteractionUse': ('refersTo',),
            'DurationConstraint': ('min', 'max'),
            'State': ('submachine', 'entryActivities', 'doActivities', 'exitActivities'),
            'Lifeline': ('selector',),
            'ObjectNode': ('ordering',),
            'CentralBufferNode': ('ordering',),
            'DataStoreNode': ('ordering',),
        }.get(kind, ())
        details = extra(o, fields)
        if details:
            row.append(details)
        if kind == 'Stereotype':
            icon = elements.get(ref(o.get('icon')), {})
            if icon.get('image') or icon.get('content'):
                row.append(asset_row({k:icon[k] for k in ('image','content','width','height') if k in icon}))
        for field in ('attributes','operations','columns','literals'):
            if o.get(field):
                row.append(field+' '+ ';'.join(member(elements.get(ref(v),{})) for v in o[field]))
        groups[scope(key)].append(row)

    for key,o in elements.items():
        kind = o['_type']
        if kind == 'UMLMessage' or not is_relationship(o):
            continue
        if 'end1' in o or 'end2' in o:
            row = [kind.removeprefix('UML'),end(o.get('end1')),'--',end(o.get('end2'))]
        elif 'source' in o or 'target' in o:
            row = [kind.removeprefix('UML'),val(o.get('source')) or '?','->',val(o.get('target')) or '?']
        else:
            continue
        if o.get('name'):
            row.append(clean(o['name']))
        if key in referenced_connectors:
            row.append('id=' + names[key])
        details = extra(o, ('guard','identifying','stereotype','handlerBody','triggers','effects','conveyed'))
        if details:
            row.append(details)
        groups[scope(key)].append(row)
    # Refer to folded parts where they are drawn without repeating their definition.
    shown_parts = defaultdict(list)
    for number, diagram in enumerate(diagrams, 1):
        for key in dict.fromkeys(v['model'] for v in diagram['views']
                                 if v['type'] in ('UMLPartView', 'SysMLPartView', 'UMLPortView')
                                 and v['model'] in folded and v['model'] in elements):
            shown_parts[key].append(str(number))
    for key, part_diagrams in shown_parts.items():
        part = elements[key]
        owner = ref(part.get('_parent'))
        row = ['Port' if part['_type'] == 'UMLPort' else 'Part', names.get(key, title(part))]
        if owner in names:
            row.append(ParentLabel('in ' + names[owner]))
        if key in endpoint_names and part.get('type'):
            row.append('type=' + val(part['type']))
        groups[','.join(part_diagrams)].append(row)
    for key in endpoint_names:
        if key in shown_parts:
            continue
        part = elements[key]
        row = [part['_type'].removeprefix('UML'), names[key]]
        if part.get('type'):
            row.append('type=' + val(part['type']))
        groups[scope(key)].append(row)

    def rectangle(view):
        coords = [view.get(key) for key in ('left', 'top', 'width', 'height')]
        if all(isinstance(coord, (int, float)) for coord in coords):
            x, y, width, height = coords
            return x, y, x + width, y + height

    def inside(bounds, points):
        x1, y1, x2, y2 = bounds
        return bool(points) and all(x1 <= x <= x2 and y1 <= y <= y2 for x, y in points)

    def edge_points(view):
        try:
            points = [tuple(map(float, point.split(':'))) for point in view.get('points', '').split(';')]
        except ValueError:
            return []
        return points if all(len(point) == 2 for point in points) else []

    # Notes and connectors may exist only as views, without a model object.
    for n,d in enumerate(diagrams,1):
        if d['type'] == 'UMLTimingDiagram':
            groups[str(n)].extend(timing_rows(d['views'], elements, val, clean))
        labels = {v['id']:names.get(v['model']) or clean(v.get('text') or v['type'] or '?')
                  for v in d['views'] if v['id']}
        subjects = [v for v in d['views'] if v['type'] == 'UMLUseCaseSubjectView']
        cases = [v for v in d['views'] if v['type'] == 'UMLUseCaseView']
        for subject in subjects:
            bounds = rectangle(subject)
            members = []
            for case in cases:
                box = rectangle(case)
                if case.get('container') == subject['id'] or (
                        not case.get('container') and bounds and box
                        and inside(bounds, (box[:2], box[2:]))):
                    members.append(labels[case['id']])
            if members:
                groups[str(n)].append(['Use case boundary', labels[subject['id']], 'drawn cases',
                                       ', '.join(dict.fromkeys(members))])
        message_views = {}
        for v in d['views']:
            if elements.get(v['model'], {}).get('_type') == 'UMLMessage':
                message_views.setdefault(v['model'], v)
        for v in d['views']:
            if v['type'] == 'UMLCombinedFragmentView':
                bounds = rectangle(v)
                positions = [str(i) for i, msg in enumerate(message_views.values(), 1)
                             if msg.get('container') == v['id'] or
                             (bounds and inside(bounds, edge_points(msg)))]
                if positions:
                    groups[str(n)].append(['Combined fragment', labels[v['id']],
                                           'drawn message rows', ','.join(positions)])
            if v['type'] == 'UMLInteractionInlineView':
                action = elements.get(v['model'], {})
                target = elements.get(ref(action.get('target')), {})
                interaction = val(target.get('refersTo')) or val(action.get('target'))
                row = ['Inline interaction', labels[v['id']]]
                if interaction:
                    row += ['refers to', interaction]
                groups[str(n)].append(row)
            if v['model'] in elements or d['type'] == 'UMLTimingDiagram' and v['type'] == 'UMLTimeTickView':
                continue
            row = [v['type'] or 'View']
            if v['tail'] or v['head']:
                row.extend([labels.get(v['tail'],'?'),'--',labels.get(v['head'],'?')])
            if v['text']:
                row.append(clean(v['text']))
            if v['type'] == 'FreelineEdgeView':
                style = extra(v, ('points', 'lineStyle', 'headEndStyle', 'tailEndStyle'))
                if style:
                    row.append(style)
            if v.get('imageData'):
                row.append(asset_row({'imageData': v['imageData']}))
            groups[str(n)].append(row)
    data['elements'] = dict(groups)

    messages = {k:o for k,o in elements.items() if o['_type']=='UMLMessage'}
    if messages:
        participants = [k for k,o in nodes.items() if o['_type']=='UMLLifeline']
        codes = {k:ascii_uppercase[i] if i<26 else f'L{i+1}' for i,k in enumerate(participants)}
        lookup = {names[k]:code for k,code in codes.items()}
        for rows in groups.values():
            for row in rows:
                if row[0] == 'Lifeline' and len(row) > 1 and row[1] in lookup:
                    row[1] = lookup[row[1]] + '=' + row[1]
        def message(o):
            a,b = [codes.get(ref(o.get(f))) or val(o.get(f)) or '?' for f in ('source','target')]
            row = [a+'>'+b]
            if o.get('sequenceNumber') not in (None,''):
                row.append('no='+val(o['sequenceNumber']))
            if o.get('messageSort'):
                row.append(val(o['messageSort']))
            row.append(val(o.get('name')) or val(o.get('signature')) or '?')
            if o.get('arguments'):
                row.append(val(o['arguments']))
            fields = ('guard','connector','iteration','stereotype')
            if o.get('name'):
                fields += ('signature',)
            details = extra(o, fields)
            if details:
                row.append(details)
            return row
        sequences = {}
        for n,d in enumerate(diagrams,1):
            if d['type'] == 'UMLTimingDiagram':
                continue
            keys = dict.fromkeys(v['model'] for v in d['views'] if v['model'] in messages)
            if keys:
                sequences[str(n)] = [message(messages[k]) for k in keys]
        hidden = [message(o) for k,o in messages.items() if not membership[k]]
        if hidden:
            sequences['off'] = hidden
        data['messagesInViewOrder'] = sequences
    return data


def as_text(data):
    def parent_of(row):
        if len(row) > 2 and isinstance(row[2], ParentLabel):
            return row[2]

    def render_row(row, indent):
        line = indent + row[0]
        for part in row[1:]:
            if part.startswith(('attributes ', 'operations ', 'columns ', 'literals ')):
                line += '\n' + indent + ' ' + part
            else:
                line += ' ' + part
        return line

    lines = ['UML summary | off = outside diagrams | -- association ends, -> directed']
    if 'project' in data:
        lines.append(data['project'])
    for n,kind,name in data['diagrams']:
        lines.append(f'{n} {kind} diagram {name}')
    for scope,rows in data['elements'].items():
        lines.append(f'[{scope}]')
        for parent, children in groupby(rows, parent_of):
            children = list(children)
            if parent and len(children) >= 3:
                lines.append(parent + ':')
                lines.extend(render_row(row[:2] + row[3:], ' ') for row in children)
            else:
                lines.extend(render_row(row, '') for row in children)
    for scope,rows in data.get('messagesInViewOrder',{}).items():
        lines.append(f'[{scope}] messages in stored view order, sender>receiver')
        lines.extend(' '.join(row) for row in rows)
    return '\n'.join(lines)+'\n'


def as_json(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n'
