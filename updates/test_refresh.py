"""Offline regression checks for source failures. Never modify production snapshots."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import tempfile,shutil,unittest,os
import sync
class RefreshTest(unittest.TestCase):
 def test_legco_outage_preserves_old_index_and_allows_fresh_press(self):
  with tempfile.TemporaryDirectory() as tmp:
   dest=Path(tmp)/'current'
   shutil.copytree(sync.OUT,dest)
   old=(dest/'source4.json').read_bytes()
   then=sync.read(dest/'sources.json',{})['立法會']['success']
   def existing(k):
    return lambda _: (sync.read(dest/f'source{k}.json',[]),[],'fixture')
   with patch.object(sync,'OUT',dest),patch.object(sync,'annual',side_effect=existing),patch.object(sync,'audit',existing(3)),patch.object(sync,'synced_legco',side_effect=TimeoutError('simulated timeout')),patch.dict(os.environ,{'PRESS_FAILED':''}),redirect_stdout(StringIO()):
    st,_=sync.run()
   self.assertEqual((dest/'source4.json').read_bytes(),old)
   self.assertTrue(st['立法會']['errors'])
   self.assertEqual(st['立法會']['success'],then)
   self.assertEqual(st['政府公報']['count'],len(sync.read(sync.BASE/'press/recent.json',{})['items']))
 def test_truncated_press_feed_does_not_replace_good_index(self):
  with tempfile.TemporaryDirectory() as tmp:
   with patch.object(sync,'BASE',Path(tmp)):
    with self.assertRaises((KeyError,ValueError)):sync.press({})
 def test_second_machine_retries_missing_feeds(self):
  rss=dict(k=4,id='L'+'0'*18,t='委員會文件',u=sync.LEG+'example1.pdf',tags=['其他'])
  question=dict(k=4,id='Q123',t='質詢',u=sync.LEG+'example2.pdf',tags=['房屋供應'])
  probe=dict(rows=[rss],errors=['Questions: offline'],note='test',day=str(sync.today))
  with patch.object(sync,'read',return_value=probe),patch.object(sync,'legco',return_value=([question],['ccounmtg offline'],'test')):
   rows,issues,_=sync.synced_legco({})
  self.assertEqual(len(rows),2);self.assertEqual(issues,[])
 def test_unknown_urls_are_not_requested(self):
  with self.assertRaises(ValueError):sync.read_questions('https://example.org/')
if __name__=='__main__':unittest.main()

