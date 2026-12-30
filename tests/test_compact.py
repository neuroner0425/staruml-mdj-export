import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent / 'skills' / 'staruml-mdj-export'
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from mdj_to_markdown import convert, normalize
from scripts.compact_model import compact, as_text


FIXTURES = Path(__file__).resolve().parent / 'fixtures'


class CompactTests(unittest.TestCase):
    def test_inlined_qualifiers_icons_and_ownership_keep_their_meaning(self):
        def element(kind, key, **fields):
            return dict(_type=kind, _id=key, **fields)

        def ref(key):
            return {'$ref': key}

        model = normalize(element('Project', 'p', ownedElements=[
            element('UMLRegion', 'region', name='Main region', vertices=[
                element('UMLState', 'ready', name='Ready', _parent=ref('region'),
                        entryActivities=[ref('start')],
                        doActivities=[ref('run')],
                        exitActivities=[ref('stop')]),
                element('UMLState', 'working', name='Working', _parent=ref('region'),
                        submachine=ref('machine')),
                element('UMLState', 'done', name='Done', _parent=ref('region'))]),
            element('UMLOpaqueBehavior', 'start', name='start', _parent=ref('ready')),
            element('UMLOpaqueBehavior', 'run', name='run', _parent=ref('ready')),
            element('UMLOpaqueBehavior', 'stop', name='stop', _parent=ref('ready')),
            element('UMLStateMachine', 'machine', name='Worker'),
            element('UMLClass', 'owner', name='Owner'),
            element('UMLAssociation', 'link', end1=element(
                'UMLAssociationEnd', 'end1', reference=ref('owner'), qualifiers=[
                    element('UMLAttribute', 'key', name='id', type='Integer')]),
                end2=element('UMLAssociationEnd', 'end2', reference=ref('owner'))),
            element('UMLStereotype', 'a', name='Custom', icon=element(
                'UMLImage', 'drawing', image='', content='draw()', width=40)),
            element('UMLStereotype', 'b', name='Empty', icon=element('UMLImage', 'empty', image='')),
            element('UMLDataStoreNode', 'queue', name='Queue', ordering='FIFO'),
            element('UMLLifeline', 'customer', name='Customer', selector='active'),
        ]))
        assets = {}
        data = compact(model, assets)
        self.assertEqual(assets, {'A1': {'image': '', 'content': 'draw()', 'width': 40}})
        rows = data['elements']['off']
        self.assertIn(['Association', 'Owner[qualifiers=id:Integer]', '--', 'Owner'], rows)
        self.assertFalse(any(row[0] in ('Image', 'Attribute') for row in rows))
        self.assertIn(['State', 'Working', 'in Main region', '[submachine=Worker]'], rows)
        self.assertIn(['DataStoreNode', 'Queue', '[ordering=FIFO]'], rows)
        self.assertIn(['Lifeline', 'Customer', '[selector=active]'], rows)
        self.assertIn(
            'in Main region:\n State Ready [entryActivities=start,doActivities=run,exitActivities=stop]\n'
            ' State Working [submachine=Worker]\n State Done\n', as_text(data))

    def test_connector_distinguishes_unnamed_folded_ports(self):
        def ref(key):
            return {'$ref': key}

        owner = {'_id': 'c', '_type': 'UMLComponent', 'name': 'Server', 'attributes': [
            {'_id': key, '_type': 'UMLPort', '_parent': ref('c')} for key in ('p1', 'p2')]}
        wire = {'_id': 'wire', '_type': 'UMLConnector', **{
            'end' + str(i): {'_id': 'e' + str(i), '_type': 'UMLConnectorEnd', 'reference': ref(key)}
            for i, key in enumerate(('p1', 'p2'), 1)}}
        diagram = {'_id': 'd', '_type': 'UMLComponentDiagram', 'ownedViews': [
            {'_id': key + 'v', '_type': kind, 'model': ref(key)}
            for key, kind in [('p1', 'UMLPortView'), ('p2', 'UMLPortView'), ('wire', 'UMLConnectorView')]]}
        rows = compact(normalize({'_id': 'p', '_type': 'Project',
                                  'ownedElements': [owner, wire, diagram]}))['elements']['1']
        ports = [row[1] for row in rows if row[0] == 'Port']
        self.assertEqual(len(set(ports)), 2)
        self.assertIn(['Connector', ports[0], '--', ports[1]], rows)

    def test_annotations_keep_path_and_externalize_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = folder / 'annotations.mdj'
            image = 'data:image/png;base64,AA=='
            icon = 'test icon payload'
            source.write_text(json.dumps({'_id': 'p', '_type': 'Project', 'ownedElements': [
                {'_id': 's', '_type': 'UMLStereotype', 'name': 'Example', 'icon': {
                    '_id': 'si', '_type': 'UMLImage', 'image': icon, 'width': 16, 'height': 16}},
                {'_id': 'd', '_type': 'UMLClassDiagram', 'ownedViews': [
                    {'_id': 'i', '_type': 'ImageView', 'imageData': image},
                    {'_id': 'f', '_type': 'FreelineEdgeView', 'points': '1:2;3:4', 'headEndStyle': 2}]}]}))
            out = folder / 'output'
            convert(source, out, 'text')
            doc = (out / 'model.ai.txt').read_text()
            self.assertIn('asset=model.assets.json#A1', doc)
            self.assertIn('ImageView asset=model.assets.json#A2', doc)
            self.assertIn('points=1:2;3:4', doc)
            self.assertNotIn(image, doc)
            assets = json.loads((out / 'model.assets.json').read_text())
            self.assertEqual(assets['A1'], {'image': icon, 'width': 16, 'height': 16})
            self.assertEqual(assets['A2']['imageData'], image)

    def test_timing_views_preserve_state_order_ticks_and_constraints(self):
        def ref(key):
            return {'$ref': key}

        def element(kind, key, **fields):
            return dict(_type=kind, _id=key, **fields)

        objects = [
            element('UMLLifeline', 'l', name='Motor'),
            element('UMLConstraint', 'idle', name='Idle'),
            element('UMLConstraint', 'running', name='Running'),
            element('UMLStateInvariant', 'a', name='First', covered=ref('l'), invariant=ref('idle')),
            element('UMLStateInvariant', 'b', name='Second', covered=ref('l'), invariant=ref('running')),
            element('UMLDurationConstraint', 'limit', name='Run limit', min='100ms', max='200ms'),
            element('UMLTimeConstraint', 'when', name='Start limit', min='0', max='100ms'),
            element('UMLMessage', 'm', name='start', source=ref('l'), target=ref('l')),
        ]
        views = [
            element('UMLTimingLifelineView', 'lv', model=ref('l')),
            element('UMLTimingStateView', 'sv', model=ref('idle'), containerView=ref('lv')),
            element('UMLTimeSegmentView', 'bv', model=ref('b'), left=200, width=100),
            element('UMLTimeSegmentView', 'av', model=ref('a'), left=100, width=100),
            element('UMLTimeTickView', 'tick', left=200, text='100ms'),
            element('UMLTimingMessageView', 'mv', model=ref('m'), tail=ref('av'), head=ref('bv'),
                    points='200:24;200:48'),
            element('UMLDurationConstraintView', 'dv', model=ref('limit'), left=200, width=100),
            element('UMLTimeConstraintView', 'tv', model=ref('when'), left=210, width=60),
            element('UMLTimeConstraintLinkView', 'link', model=ref('when'), tail=ref('mv'), head=ref('tv')),
        ]
        objects.append(element('UMLTimingDiagram', 'd', name='Motor timing', ownedViews=views))
        data = compact(normalize(element('Project', 'p', ownedElements=objects)))
        rows = data['elements']['1']
        self.assertEqual([row for row in rows if row[0] == 'Time segment'], [
            ['Time segment', 'First', 'Motor', 'Idle', 'x=100..200'],
            ['Time segment', 'Second', 'Motor', 'Running', 'x=200..300'],
        ])
        self.assertIn(['Tick', 'x=200', '100ms'], rows)
        self.assertIn(['Timing state', 'Idle', 'on', 'Motor'], rows)
        self.assertIn(['Timing message', 'First', '->', 'Second', 'start', 'x=200->200'], rows)
        self.assertIn(['Duration constraint', 'Run limit', '100ms..200ms', 'x=200..300'], rows)
        self.assertIn(['Time constraint', 'Start limit', '0..100ms', 'on', 'start'], rows)
        self.assertEqual(data['messagesInViewOrder'], {})

    def test_composite_structure_and_sysml_fixture_details(self):
        def projection(fixture):
            source = FIXTURES / fixture
            return compact(normalize(json.loads(source.read_text())))

        data = projection('staruml-all-types.mdj')
        diagram_ids = {name: str(number) for number, _, name in data['diagrams']}
        rows = data['elements'][diagram_ids['Valid UMLCompositeStructureDiagram']]
        self.assertEqual([row[1] for row in rows if row[0] == 'Part'], ['Part1', 'Part2'])
        for name in ('Valid SysMLInternalBlockDiagram', 'Valid SysMLParametricDiagram'):
            rows = data['elements'][diagram_ids[name]]
            properties = [row for row in rows if row[0] == 'SysMLProperty']
            self.assertEqual(len(properties), 2)
            for row in properties:
                self.assertIn('[aggregation=composite]', row)

        data = projection('staruml-various.mdj')
        self.assertIn('[id=1,text=Fast,risk=Low,verifyMethod=Test]', as_text(data))

    def test_shared_names_and_end_semantics(self):
        a, b = {'$ref':'a'}, {'$ref':'b'}
        model = normalize({'_id':'p','_type':'Project','ownedElements':[
            {'_id':'a','_type':'UMLClass','name':'Node','attributes':[
                {'_id':'x','_type':'UMLAttribute','name':'child','type':b,'aggregation':'composite'}],
             'operations':[{'_id':'f','_type':'UMLOperation','name':'read(int)'}]},
            {'_id':'b','_type':'UMLClass','name':'Node'},
            {'_id':'r','_type':'UMLAssociation',
             'end1':{'_id':'e','_type':'UMLAssociationEnd','reference':a,'visibility':'private'},
             'end2':{'_id':'t','_type':'UMLAssociationEnd','reference':b,'multiplicity':'0..*'}},
            *[{'_id':i,'_type':'UMLClassDiagram','name':'Main','ownedViews':[
                {'_id':i+'v','_type':'UMLClassView','model':a}]} for i in ('d','z')]]})
        data = compact(model)
        left = data['elements']['1,2'][0][1]
        right = data['elements']['off'][0][1]
        self.assertNotEqual(left, right)
        doc = as_text(data)
        self.assertIn(f'{left}[visibility=private] -- {right}[multiplicity=0..*]',doc)
        self.assertIn(f'child:{right}[aggregation=composite]',doc)
        self.assertNotIn('read(int)()',doc)

    def test_order_repeated_calls_and_hidden_messages(self):
        model = normalize({'_id':'p','_type':'Project','ownedElements':[
            {'_id':'l','_type':'UMLLifeline','name':'Client'},
            *[{'_id':i,'_type':'UMLMessage','source':{'$ref':'l'},'target':{'$ref':'l'},
               'name':'call','sequenceNumber':i} for i in ('1','2','3')],
            {'_id':'d','_type':'UMLSequenceDiagram','ownedViews':[
                {'_id':i+'v','_type':'UMLSeqMessageView','model':{'$ref':i}} for i in ('2','1')]}]})
        messages = compact(model)['messagesInViewOrder']
        self.assertEqual(messages['1'],[['A>A','no=2','call'],['A>A','no=1','call']])
        self.assertEqual(messages['off'],[['A>A','no=3','call']])

    def test_single_file_exports(self):
        for mode, filename in [('json','model.compact.json'),('text','model.ai.txt')]:
            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp)
                convert(FIXTURES / 'staruml-various.mdj',dest,mode)
                self.assertEqual(list(dest.iterdir()),[dest/filename])
                content = (dest/filename).read_text()
                self.assertIn('SysMLSatisfy',content)
                if mode == 'json':
                    self.assertEqual(len(json.loads(content)['diagrams']),6)
