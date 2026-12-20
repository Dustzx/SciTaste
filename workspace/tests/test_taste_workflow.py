"""Bounded no-call checks for explicit source-bound preference iterations."""
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import taste_workflow as tw


def manifest():
    return {'pack_id': 'test', 'title': 'Test only', 'project_id': 'test-project', 'stage': 'figure',
            'scope': 'teaser', 'prompt': 'Compare two structures',
            'provenance': {'kind': 'session_agent', 'source': 'isolated test fixture', 'version': 'test-1'},
            'references': [{'id': 'r1', 'title': 'Reference', 'content': 'Actual test fixture text', 'source': 'test'}],
            'candidates': [{'id': 'a', 'title': 'A', 'content': 'Sequence structure', 'source': 'test', 'difference': 'Sequence'},
                           {'id': 'b', 'title': 'B', 'content': 'Comparison structure', 'source': 'test', 'difference': 'Comparison'}]}


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = patch.object(tw, 'STORE', Path(self.temp.name))
        self.store.start()
        self.owner = tw.owner_id('a' * 64)
        self.other = tw.owner_id('b' * 64)
        self.pack = tw.import_pack(manifest())
        self.round = tw.mutate(self.owner, 'start', {'pack_sha256': self.pack['pack_sha256']})

    def tearDown(self):
        self.store.stop()
        self.temp.cleanup()

    def feedback(self, **changes):
        value = {'round_id': self.round['round_id'], 'expected_revision': self.round['revision'],
                 'pack_sha256': self.pack['pack_sha256'], 'decision': 'select', 'selected_ids': ['a'],
                 'notes': 'Prefer this sequence for this purpose', 'preference': ''}
        value.update(changes)
        self.round = tw.mutate(self.owner, 'feedback', value)
        return self.round

    def ctx(self, owner=None, **changes):
        values = {'project_id': 'test-project', 'stage': 'figure', 'scope': 'teaser'}
        values.update(changes)
        return tw.context(owner or self.owner, **values)

    def test_explicit_feedback_exact_owner_project_stage_scope_and_no_invented_style(self):
        self.assertEqual(self.ctx()['preferences_status'], 'unknown_no_explicit_feedback')
        self.assertIsNone(self.round['feedback'])
        self.feedback(notes='')
        self.assertEqual(self.ctx()['preference_evidence'][0]['feedback']['notes'], '')
        self.assertEqual(self.ctx()['preference_evidence'][0]['feedback']['preference'], '')
        for values in ({'owner': self.other}, {'project_id': 'another'}, {'stage': 'writing'}, {'scope': 'other'}):
            self.assertFalse(self.ctx(**values)['preference_evidence'])
        with self.assertRaises(tw.TasteError):
            tw._round(self.other, self.round['round_id'])

    def test_revision_candidate_binding_mix_reject_and_withdraw(self):
        for changes in ({'expected_revision': 0}, {'pack_sha256': '0' * 64}, {'selected_ids': []},
                        {'decision': 'mix', 'selected_ids': ['a']}, {'decision': 'reject', 'selected_ids': ['a']}):
            with self.assertRaises(tw.TasteError):
                self.feedback(**changes)
        self.feedback(decision='mix', selected_ids=['a', 'b'], preference='Use A order and B framing')
        self.feedback(decision='withdraw', selected_ids=[], notes='')
        self.assertFalse(self.ctx()['preference_evidence'])
        self.assertEqual(len(self.round['events']), 2)

    def test_next_task_fulfillment_is_source_bound_and_withdrawal_invalidates(self):
        self.feedback()
        pending = tw.mutate(self.owner, 'next', {'round_id': self.round['round_id'], 'expected_revision': self.round['revision']})
        task = tw.generation_task(pending)
        self.assertEqual(task['execution_status'], 'prepared_not_executed')
        self.assertEqual(pending['generation_context']['included_evidence_count'], 1)
        private_pack = tw.import_pack(manifest(), owner=self.owner)
        result = tw.fulfill(self.owner, pending['round_id'], 1, private_pack, task['context_sha256'])
        self.assertEqual(result['generation_context_status'], 'producer_bound_output')
        self.assertNotIn(private_pack['pack_sha256'], [p['pack_sha256'] for p in tw.snapshot(self.other)['packs']])
        pending = tw.mutate(self.owner, 'next', {'round_id': self.round['round_id'], 'expected_revision': self.round['revision']})
        self.feedback(decision='withdraw', selected_ids=[], notes='')
        with self.assertRaisesRegex(tw.TasteError, '反馈已变化'):
            tw.fulfill(self.owner, pending['round_id'], 1, private_pack, pending['generation_context']['context_sha256'])

    def test_context_bounded_no_candidate_fulltext_and_integrity(self):
        self.feedback(notes='n' * 8000, preference='p' * 4000)
        ctx = self.ctx()
        self.assertTrue(ctx['context_truncated'])
        self.assertNotIn('content', ctx['preference_evidence'][0]['candidates'][0])
        self.assertLess(len(ctx['prompt']), 30000)
        path = Path(self.temp.name) / 'users' / self.owner / 'rounds' / self.round['round_id'] / '00000002.json'
        altered = json.loads(path.read_text())
        altered['feedback']['notes'] = 'tampered'
        path.write_text(json.dumps(altered))
        with self.assertRaisesRegex(tw.TasteError, '完整性'):
            tw._round(self.owner, self.round['round_id'])

    def test_duplicate_candidates_and_writing_native_advisory(self):
        value = manifest()
        value['candidates'][1]['content'] = value['candidates'][0]['content']
        with self.assertRaisesRegex(tw.TasteError, '相同'):
            tw.import_pack(value)
        value = manifest()
        value['stage'] = 'writing'
        pack = tw.import_pack(value)
        self.assertFalse(pack['writing_taste_assessments']['a']['scientific_quality_established'])

    def test_http_csrf_same_origin_and_owner_isolation(self):
        from serve_web import Handler
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f'http://127.0.0.1:{server.server_port}/api/taste-iteration/'
        try:
            request = urllib.request.Request(url + 'session', headers={'X-SciTaste-User': 'a' * 64})
            with urllib.request.urlopen(request) as response:
                data = json.load(response)
            self.assertEqual(data['owner_id'], self.owner)
            for headers, expected in (({}, 403), ({'X-SciTaste-User': 'a' * 64}, 403),
                                      ({'X-SciTaste-User': 'a' * 64, 'Origin': 'http://evil.invalid'}, 403)):
                request = urllib.request.Request(url + 'start', data=json.dumps({'pack_sha256':self.pack['pack_sha256']}).encode(),
                                                 headers={'Content-Type':'application/json', **headers})
                with self.assertRaises(urllib.error.HTTPError) as result:
                    urllib.request.urlopen(request)
                self.assertEqual(result.exception.code, expected)
            request = urllib.request.Request(url + 'start', data=json.dumps({'pack_sha256':self.pack['pack_sha256']}).encode(),
                                             headers={'Content-Type':'application/json', 'X-SciTaste-User':'b' * 64,
                                                      'X-FastResearch-CSRF':data['csrf_token']})
            with urllib.request.urlopen(request) as response:
                other_round = json.load(response)
            self.assertEqual(other_round['owner_id'], self.other)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    unittest.main()
