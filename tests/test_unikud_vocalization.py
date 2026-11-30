import importlib.util
import sys
from pathlib import Path
import unittest

SCRIPTS=Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(SCRIPTS))
import vocalize_batch as v
from run_workflow import stage_command
from unikud_local import MAX_INPUT, UnikudLocal

class Fake:
    def __init__(self, fn): self.fn=fn;self.calls=[]
    def predict(self, text):
        self.calls.append(text)
        return self.fn(text)

class UnikudTest(unittest.TestCase):
    def test_source_marks_and_phonetic_letters_stay(self):
        c=Fake(lambda s:'מֻשָׂה גּוֹיִים')
        out=v.unikud_record({},'מֹשֶׁה גויים',c,'rabbinic',100)
        self.assertEqual(c.calls,['משה גויים'])
        self.assertEqual(out['vocalized_text'],'מֹשֶׁה גּוֹיִים')
        self.assertEqual(out['transliteration_input'],out['vocalized_text'])
        self.assertEqual(out['phonetic_normalization'],[])
    def test_locked_source_auxiliary_marks(self):
        c=Fake(lambda s:'שָׁלוֹם מֻשָׂה')
        out=v.unikud_record({},'שָׁלֹֽום מֹשֶׁה',c,'rabbinic',100)
        # Deliberately use same consonants and check source marks are retained.
        self.assertIn('לֹֽ',out['vocalized_text'])
        self.assertTrue(out['vocalized_text'].endswith('מֹשֶׁה'))
    def test_deletion_fails(self):
        with self.assertRaisesRegex(ValueError,'changes source characters'):
            v.unikud_record({},'גויים',Fake(lambda _: 'גּוֹיִם'),'rabbinic',100)
    def test_reference_review_bypasses_model(self):
        old={'vocalized_text':'מֹשֶׁה','source_sha256':v.digest('משה'),
             'niqqud_context_review':{'reviewed_sha256':v.digest('מֹשֶׁה'),'unresolved':0}}
        c=Fake(lambda s:self.fail('reviewed text called model'))
        self.assertEqual(v.unikud_record(old,'משה',c,'rabbinic',100)['vocalized_text'],'מֹשֶׁה')
        with self.assertRaisesRegex(ValueError,'Stale'):
            v.unikud_record(old,'שמע',c,'rabbinic',100)
    def test_long_input_reassembles_and_aramaic_is_flagged(self):
        source='  '.join(['אָמַר']*900)
        c=Fake(lambda t:t.replace('אמר','אָמַר'))
        out=v.unikud_record({'language':'arc'},source,c,'rabbinic',MAX_INPUT)
        self.assertEqual(out['vocalized_text'],source)
        self.assertGreater(len(c.calls),1)
        self.assertTrue(max(map(len,c.calls))<=MAX_INPUT)
        self.assertEqual(out['vocalization_status'],'needs_attention')
        self.assertIn('aramaic_context_review_required',{x['code'] for x in out['vocalization_flags']})
    def test_cli_workflow_uses_unikud(self):
        import json
        ex=SCRIPTS.parent/'examples/document.json'
        cfg=json.loads(ex.read_text())
        command=stage_command(cfg,ex.parent,'vocalize')
        self.assertEqual(command[command.index('--provider')+1],'unikud')
    def test_local_input_limit_checked_before_loading(self):
        with self.assertRaisesRegex(ValueError,'2,046'):
            UnikudLocal(Path('.'),1).predict('א'*(MAX_INPUT+1))

if __name__=='__main__':
    unittest.main()
