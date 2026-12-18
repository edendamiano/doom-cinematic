"""Release regression tests. Run from the top level with python3 -m unittest discover."""
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from studio import verify
class NativePetTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.file=Path(__file__).resolve().parent.parent/'release'/'Doom.zip'
  cls.files=verify.unpack(cls.file)
 def test_repeat_install(self):
  with TemporaryDirectory() as tmp:
   for _ in range(2):verify.install(self.files,tmp)
   target=Path(tmp)/'pets'/verify.ID
   self.assertEqual({f.name:f.read_bytes() for f in target.iterdir()},self.files)
 def test_does_not_overwrite_user_edits(self):
  with TemporaryDirectory() as tmp:
   target=Path(tmp)/'pets'/verify.ID
   target.mkdir(parents=True)
   manifest=target/'pet.json';manifest.write_text('edited')
   with self.assertRaises(FileExistsError):verify.install(self.files,tmp)
   self.assertEqual(manifest.read_text(),'edited')
   self.assertFalse((target/'spritesheet.webp').exists())
 def test_invalid_archive(self):
  f=io.BytesIO()
  with ZipFile(f,'w') as z:z.writestr('../unrelated.txt','test')
  with self.assertRaises(ValueError):verify.unpack(f)
 def test_corrupt_image(self):
  f=io.BytesIO()
  with ZipFile(f,'w') as z:
   for name,payload in self.files.items():
    z.writestr(verify.ID+'/'+name,payload[:-25] if name.endswith('.webp') else payload)
  with self.assertRaises(ValueError):verify.unpack(f)
 def test_timing(self):
  from studio import pacing
  ticks=verify.timeline(self.files[verify.FILES[1]])
  self.assertEqual(ticks,[ms for _,ms in pacing.resting()])
  names=[n.split('-')[0] for n,_ in pacing.resting()]
  starts=[k for i,k in enumerate(names) if k!='breath' and k!=names[i-1]]
  self.assertEqual(starts,list(pacing.SPELLS))
  self.assertGreaterEqual(sum(ticks),150000)
  layout=pacing.layout()
  self.assertEqual(len({layout[(4,c)] for c in range(4)}),1)
  self.assertEqual(layout[(4,0)],'greet-12')
  self.assertEqual(layout[(0,0)],layout[(0,6)])
  self.assertTrue(all(layout[(8,c)].startswith('throne-') for c in range(4)))
 def test_quiet_work(self):
  from studio import pacing
  cells=pacing.layout()
  self.assertTrue(all(cells[7,c].startswith('relic-') for c in range(4)))
  self.assertEqual(pacing.SPELLS[1],'legion')
  self.assertEqual(pacing.SPELLS.count('ascend'),1)
 def test_bounds(self):
  web=bytearray(self.files[verify.FILES[1]])
  base=web.index(b'ANMF')
  nxt=base+8+int.from_bytes(web[base+4:base+8],'little')
  self.assertEqual(web[nxt:nxt+4],b'ANMF')
  web[nxt+11]=1
  with self.assertRaises(ValueError):verify.timeline(bytes(web))
 def test_atlas(self):
  try:import PIL
  except ImportError:self.skipTest('Pillow enables full pixel inspection')
  verify.atlas_check(self.files)
if __name__=='__main__':unittest.main()
