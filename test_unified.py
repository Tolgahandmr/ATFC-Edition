import unittest
from unified import select_full,latest,inspect
def meta(p,series='0.8'):
 v=f'{series}.{p}';name=f'LarpMoreBetter-{v}.zip'
 return {'tag_name':'v'+v,'assets':[{'name':name,'browser_download_url':f'https://github.com/larp-more-better/larp-more-better/releases/download/v{v}/{name}','digest':'sha256:'+'a'*64}]}
class Pipeline(unittest.TestCase):
 def test_latest(self):
  self.assertEqual(latest([meta(1),meta(4),meta(2)],set(),3)['tag_name'],'v0.8.4')
  self.assertIsNone(latest([meta(4)],{'v8.4.3'},3))
  self.assertIsNotNone(latest([meta(4)],{'v8.4.3'},4))
 def test_new_series(self):
  with self.assertRaises(ValueError):latest([meta(1),meta(1,'0.9')],set())
 def test_digest(self):
  with self.assertRaises(ValueError):inspect(meta(1),b'bad')
 def test_source(self):
  m=meta(1);m['assets'][0]['browser_download_url']='https://example.com/f.zip'
  with self.assertRaises(ValueError):select_full(m)
if __name__=='__main__':unittest.main()
