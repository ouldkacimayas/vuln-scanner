import unittest, tempfile, json
from app import ROOT, init, save, normalize

class Tests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT.parent/'samples'/'scan_exploits_exemple.json').read_text())

    def test_counts(self):
        rows=normalize(self.data)['rows']
        self.assertEqual(len(rows),292)
        self.assertEqual(len({r[3] for r in rows.values()}),203)

    def test_duplicate(self):
        db=init(':memory:')
        for _ in range(2):
            save(db,'/import',self.data)
        self.assertEqual(db.execute('select count(*) from audits').fetchone()[0],1)
        db.close()

    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=tmp+'/test.db'
            db=init(path)
            with db:
                for i in [2,4]:
                    save(db,'/edit',dict(key='test',fields=[i,'Nadya','','ok']))
            db.close()
            db=init(path)
            self.assertEqual([json.loads(r[0])[0] for r in db.execute('select fields from changes order by rowid')],[2,4])
            db.close()

    def test_invalid(self):
        with self.assertRaises(KeyError):
            normalize({})
