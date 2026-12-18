"""Render the entire articulated set, including the native directional poses."""
from pathlib import Path
import sys,subprocess
if __name__=='__main__':
 subprocess.run([sys.executable,str(Path(__file__).with_name('gesture.py')),'beauty','3','18'],check=True)
