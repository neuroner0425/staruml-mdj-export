import json
from pathlib import Path
import sys
import tempfile
import unittest

SKILL_DIR = Path(__file__).resolve().parent.parent / 'skills' / 'staruml-mdj-export'
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from mdj_to_markdown import convert, normalize, render
from scripts.ai_markdown import render_ai_model

FIXTURES = Path(__file__).resolve().parent / 'fixtures'


class ConversionTests(unittest.TestCase):
    def test_staruml_generated_multi_diagram(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(convert(FIXTURES / 'staruml-generated.mdj', Path(directory)), 3)
            output = Path(directory)
            model = json.loads((output / 'model.json').read_text())
            self.assertEqual([d['type'] for d in model['diagrams']],
                             ['UMLClassDiagram', 'UMLClassDiagram', 'UMLSequenceDiagram'])
            cls = (output / model['diagrams'][1]['markdown']).read_text()
            seq = (output / model['diagrams'][2]['markdown']).read_text()
            self.assertIn('C1 "1" -- "0..*" C2 : places', cls)
            self.assertIn('P1->>P2: placeOrder()', seq)
            self.assertIn('P2->>P1: confirmation', seq)
            self.assertIn('Message order follows', seq)
            self.assertTrue(all(d['id'] in model['elements'] for d in model['diagrams']))

    def test_shared_elements_and_unsupported_diagrams(self):
        ref = lambda i: {'$ref': i}
        project = {'_type': 'Project', '_id': 'p', 'ownedElements': [
            {'_type': 'UMLClass', '_id': 'c', 'name': 'Shared'},
            {'_type': 'UMLClassDiagram', '_id': 'd1', 'name': 'Same', 'ownedViews': [
                {'_type': 'UMLClassView', '_id': 'v1', 'model': ref('c')}]},
            {'_type': 'UMLClassDiagram', '_id': 'd2', 'name': 'Same', 'ownedViews': [
                {'_type': 'UMLClassView', '_id': 'v2', 'model': ref('c')}]},
            {'_type': 'UMLActivityDiagram', '_id': 'd3', 'ownedViews': []}]}
        model = normalize(project)
        self.assertEqual(len([x for x in model['elements'] if x == 'c']), 1)
        self.assertEqual([d['views'][0]['model'] for d in model['diagrams'][:2]], ['c', 'c'])
        self.assertIn('generic diagram overview', render(model, model['diagrams'][2]))
        self.assertIn('No visible elements', render(model, model['diagrams'][2]))
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            (p / 'input.mdj').write_text(json.dumps(project))
            convert(p / 'input.mdj', p / 'out')
            self.assertTrue((p / 'out/diagrams/01-Same.md').exists())
            self.assertTrue((p / 'out/diagrams/02-Same.md').exists())

    def test_staruml_various_diagrams_have_mermaid(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            self.assertEqual(convert(FIXTURES / 'staruml-various.mdj', output), 6)
            model = json.loads((output / 'model.json').read_text())
            docs = {d['type']: (output / d['markdown']).read_text() for d in model['diagrams']}
            self.assertIn('[*] --> S2', docs['UMLStatechartDiagram'])
            self.assertIn('UMLTransition: start', docs['UMLStatechartDiagram'])
            self.assertIn('FCFlow: yes', docs['FCFlowchartDiagram'])
            self.assertIn('ERDRelationship: places', docs['ERDDiagram'])
            self.assertIn('MMEdge:', docs['MMMindmapDiagram'])
            self.assertIn('SysMLSatisfy:', docs['SysMLRequirementDiagram'])
            self.assertTrue(all('```mermaid' in doc for doc in docs.values()))

    def test_nested_and_unresolved_views_are_retained(self):
        project = {'_type': 'Project', '_id': 'p', 'ownedElements': [
            {'_type': 'UMLClass', '_id': 'a', 'name': 'A'},
            {'_type': 'UMLClass', '_id': 'b', 'name': 'B'},
            {'_type': 'CustomDiagram', '_id': 'd', 'ownedViews': [
                {'_type': 'CustomView', '_id': 'v1', 'model': {'$ref': 'a'}, 'subViews': [
                    {'_type': 'CustomView', '_id': 'v2', 'model': {'$ref': 'b'}}]},
                {'_type': 'CustomEdgeView', '_id': 'v3', 'tail': {'$ref': 'v1'}, 'head': {'$ref': 'v2'}},
                {'_type': 'CustomEdgeView', '_id': 'v4', 'tail': {'$ref': 'v1'}, 'head': {'$ref': 'missing'}}]}]}
        model = normalize(project)
        self.assertEqual(model['diagrams'][0]['views'][1]['parent_view'], 'v1')
        doc = render(model, model['diagrams'][0])
        self.assertIn('V1 -->|', doc)
        self.assertIn('endpoint outside', doc)
        self.assertIn('Nested views', doc)

    def test_all_staruml_factory_diagram_types(self):
        expected = set("""UMLClassDiagram UMLCompositeStructureDiagram UMLPackageDiagram
            UMLObjectDiagram UMLComponentDiagram UMLDeploymentDiagram UMLProfileDiagram
            UMLUseCaseDiagram UMLSequenceDiagram UMLCommunicationDiagram UMLTimingDiagram
            UMLInteractionOverviewDiagram UMLInformationFlowDiagram UMLStatechartDiagram
            UMLActivityDiagram AWSDiagram AzureDiagram GCPDiagram BPMNDiagram C4Diagram
            SysMLRequirementDiagram SysMLBlockDefinitionDiagram SysMLInternalBlockDiagram
            SysMLParametricDiagram ERDDiagram WFWireframeDiagram MMMindmapDiagram
            FCFlowchartDiagram DFDDiagram""".split())
        diagrams = []
        for name in ('staruml-all-types.mdj', 'staruml-generated.mdj',
                     'staruml-various.mdj', 'staruml-interactions.mdj'):
            model = normalize(json.loads((FIXTURES / name).read_text()))
            for diagram in model['diagrams']:
                self.assertIn('```mermaid', render(model, diagram), (name, diagram['type']))
            diagrams.extend(model['diagrams'])
        self.assertEqual(expected, {d['type'] for d in diagrams})
        communication = next(d for d in diagrams if d['name'] == 'Real UMLCommunicationDiagram')
        self.assertGreaterEqual(sum(v['type'] == 'UMLCommLifelineView' for v in communication['views']), 2)

    def test_empty_class_diagram_does_not_emit_invalid_specialized_block(self):
        model = normalize({'_type': 'Project', '_id': 'p', 'ownedElements': [
            {'_type': 'UMLClassDiagram', '_id': 'd', 'ownedViews': []}]})
        doc = render(model, model['diagrams'][0])
        self.assertNotIn('```mermaid\nclassDiagram\n```', doc)
        self.assertIn('No visible elements', doc)

    def test_nested_class_member_is_not_reported_as_unsupported(self):
        ref = lambda i: {'$ref': i}
        model = normalize({'_type': 'Project', '_id': 'p', 'ownedElements': [
            {'_type': 'UMLClass', '_id': 'c', 'name': 'Example', 'attributes': [
                {'_type': 'UMLAttribute', '_id': 'a', '_parent': ref('c'), 'name': 'field'}]},
            {'_type': 'UMLClassDiagram', '_id': 'd', 'ownedViews': [
                {'_type': 'UMLClassView', '_id': 'v', 'model': ref('c'), 'subViews': [
                    {'_type': 'UMLAttributeView', '_id': 'av', 'model': ref('a')}]}]}]})
        doc = render(model, model['diagrams'][0])
        self.assertIn('C1 : +field', doc)
        self.assertNotIn('Unsupported element: UMLAttribute', doc)

    def test_ai_model_distinguishes_names_relationships_and_sequences(self):
        ref = lambda i: {'$ref': i}
        project = {'_type': 'Project', '_id': 'p', 'ownedElements': [
            {'_type': 'UMLClass', '_id': 'a', 'name': 'Same', 'attributes': [
                {'_type': 'UMLAttribute', '_id': 'att', 'name': 'amount', 'type': 'int'}]},
            {'_type': 'UMLClass', '_id': 'b', 'name': 'Same'},
            {'_type': 'UMLDependency', '_id': 'r', 'source': ref('a'), 'target': ref('b')},
            {'_type': 'UMLLifeline', '_id': 'l1', 'name': 'Caller'},
            {'_type': 'UMLLifeline', '_id': 'l2', 'name': 'Service'},
            {'_type': 'UMLMessage', '_id': 'm1', 'source': ref('l1'), 'target': ref('l2'), 'name': 'first'},
            {'_type': 'UMLMessage', '_id': 'm2', 'source': ref('l2'), 'target': ref('l1'), 'name': 'second'},
            {'_type': 'UMLSequenceDiagram', '_id': 'd', 'ownedViews': [
                {'_type': 'UMLSeqMessageView', '_id': 'v2', 'model': ref('m2')},
                {'_type': 'UMLSeqMessageView', '_id': 'v1', 'model': ref('m1')}]}]}
        model = normalize(project)
        doc = render_ai_model(model)
        ids = {key: f'E{i}' for i, key in enumerate(model['elements'], 1)}
        self.assertIn(f"{ids['a']} Same → {ids['b']} Same", doc)
        self.assertIn('Attributes: amount: int', doc)
        self.assertLess(doc.index(': second'), doc.index(': first'))
        self.assertIn('can differ from visual time order', doc)

    def test_conversion_adds_ai_file_without_changing_json(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            source = FIXTURES / 'sample.mdj'
            convert(source, output)
            expected = normalize(json.loads(source.read_text()))
            for d in expected['diagrams']:
                d['markdown'] = 'diagrams/01-Main.md'
            self.assertEqual(json.loads((output / 'model.json').read_text()), expected)
            doc = (output / 'model.ai.md').read_text()
            self.assertIn('Duck [UMLClass]', doc)
            self.assertIn('UMLAssociation:', doc)
            self.assertIn('Class1 [UMLClass]', doc)  # not present in the diagram

    def test_model_elements_not_shown_in_diagrams_are_kept(self):
        project = json.loads((FIXTURES / 'sample.mdj').read_text())
        model = normalize(project)
        self.assertTrue(any(x.get('name') == 'Class1' for x in model['elements'].values()))
        self.assertFalse(any(x.get('_type', '').endswith('View') for x in model['elements'].values()))


if __name__ == '__main__':
    unittest.main()
