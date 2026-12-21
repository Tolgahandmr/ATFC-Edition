import unittest,copy
from release import next_release,select,unpack
def meta(n):
 v=f'0.8.{n}';old=f'0.8.{n-1}';name=f'LarpMoreBetter-{v}-dropin-from-{old}.zip'
 return {'tag_name':'v'+v,'assets':[{'name':name,'browser_download_url':f'https://github.com/larp-more-better/larp-more-better/releases/download/v{v}/{name}','digest':'sha256:'+'a'*64}]}
class Releases(unittest.TestCase):
 def test_order(self):
  self.assertEqual(next_release([meta(4),meta(3),meta(2),meta(1)],set())['tag_name'],'v0.8.2')
  self.assertEqual(next_release([meta(4),meta(3),meta(2)],{'v0.8.2'})['tag_name'],'v0.8.3')
  self.assertIsNone(next_release([meta(2)],{'v0.8.2'}))
  self.assertIsNone(next_release([meta(1)],set()))
 def test_gap(self):
  with self.assertRaises(ValueError):next_release([meta(3)],set())
 def test_prerelease(self):
  new=meta(2);new['prerelease']=True
  self.assertIsNone(next_release([new],set()))
 def test_invalid(self):
  m=meta(2);m['assets'][0]['browser_download_url']='https://example.invalid/x'
  with self.assertRaises(ValueError):select(m)
  with self.assertRaises(ValueError):unpack(meta(2),b'bad')
if __name__=='__main__':unittest.main()
