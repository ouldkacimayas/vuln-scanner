import json
import unittest
from app import ROOT, init, normalize, save
from validation import identity, review, metrics


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.db = init(':memory:')
        self.addCleanup(self.db.close)
        self.data = json.loads((ROOT.parent/'samples'/'scan_exploits_exemple.json').read_text())
        save(self.db, '/import', self.data)
        self.query = dict(uid=identity(normalize(self.data)))
        self.rows = review(self.db, self.query)['rows']

    def test_strata(self):
        from collections import Counter
        self.assertEqual(Counter(r['priority'] for r in self.rows),
                         {'Urgent': 4, 'Élevée': 10, 'Moyenne': 10, 'Faible': 6})
        self.assertEqual(self.rows, review(self.db, self.query)['rows'])

    def test_demo_isolated(self):
        stats = review(self.db, {'demo': True})['stats']
        self.assertEqual([stats[k] for k in ('precision','fdr','uncertain','coverage')],
                         [77.78,22.22,10,10.27])
        self.assertEqual(review(self.db, self.query)['stats']['reviewed'], 0)

    def test_revision_and_isolation(self):
        q = dict(self.query, key=self.rows[0]['key'], verdict='Confirmé', source='A', reason='B')
        self.assertEqual(review(self.db, q)['stats']['precision'], 100)
        q['verdict']='Indéterminé'
        self.assertIsNone(review(self.db, q)['stats']['precision'])
        self.data['scan_info']['date']='2026-12-16'
        save(self.db, '/import', self.data)
        self.assertEqual(review(self.db, dict(uid=identity(normalize(self.data))))['stats']['reviewed'],0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            review(self.db, dict(self.query, key=self.rows[0]['key'], verdict='Confirmé',
                                 source='', reason='B'))
        self.assertIsNone(metrics([],0)['coverage'])
