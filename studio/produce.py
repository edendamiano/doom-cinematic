"""Render a subset, e.g. python produce.py tests 2 12 legion:28 ascend:19."""
from pathlib import Path
import sys,subprocess
if __name__=='__main__':
 if len(sys.argv)<5:raise SystemExit(__doc__)
 subprocess.run([sys.executable,str(Path(__file__).with_name('gesture.py')),*sys.argv[1:]],check=True)
