import importlib.util, pathlib, unittest
src=pathlib.Path(__file__).parents[1]/'scripts/niqqud_review_loop.py'
spec=importlib.util.spec_from_file_location('loop',src); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Test(unittest.TestCase):
 def test_exact_source(self):
  self.assertTrue(m.candidate_ok('משה פתח.', 'מֹשֶׁה פָּתַח.'))
  self.assertFalse(m.candidate_ok('משה פתח.', 'מֹשֶׁא פָּתַח.'))
  self.assertFalse(m.candidate_ok('משה פתח.', 'מֹשֶׁה פָּתַח!'))
  self.assertFalse(m.candidate_ok('משה פתח.', 'מֹשֶׁה֕ פָּתַח.'))
 def test_holds_dont_game_threshold(self):
  rows=[dict(id='1',source='שלום',gold='שָׁלוֹם',genre='A')]
  self.assertEqual(m.scores(rows,{'1':dict(text='שָׁלוֹם',hold=True)}),{'A':[0,1,1]})
  self.assertEqual(m.scores(rows,{'1':dict(text='שָׁלוֹם',hold=False)}),{'A':[1,1,0]})
 def test_separate_genres(self):
  self.assertFalse(m.enough({'A':[500,500,0],'B':[99,100,0]},['A','B']))
  self.assertTrue(m.enough({'A':[500,500,0],'B':[500,500,0]},['A','B']))
 def test_context_with_provenance(self):
  q=dict(type='translation',ref='Example 1',text='Reading clue',license='Public Domain',source_url='https://www.sefaria.org')
  self.assertEqual(m.evidence({'evidence':[q]}),[q])
  self.assertEqual(m.evidence({'evidence':[dict(q,license='unknown')]}),[])
if __name__=='__main__':unittest.main()
