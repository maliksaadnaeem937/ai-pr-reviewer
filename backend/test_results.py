import unittest
from app.graph.results import normalize, summarize_files

class Coverage(unittest.TestCase):
    def test_invalid(self):
        for value in ('{}',None,'{"issues":[{}]}','bad','[]'):
            self.assertIn("skipped",normalize("x",value))

    def test_provider(self):
        row=normalize("actual.py",[{"text":'```json\n{"filename":"wrong","issues":[]}\n```'}])
        self.assertEqual(row,dict(filename="actual.py",issues=[]))

    def test_totals(self):
        results=summarize_files([normalize("b",""),normalize("a",'{"issues":[{"severity":"low","comment":"Document it"}]}')])
        self.assertEqual([results[k] for k in ("files_reviewed","files_skipped","total_issues")],[1,1,1])
        self.assertEqual(results["file_reviews"][0]["filename"],"a")

if __name__=="__main__":
    unittest.main()
