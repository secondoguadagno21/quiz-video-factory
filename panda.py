"""Lancia il motore per Ultimate Panda Quiz (inglese) invece che per Quiz Divertenti Italia.
python panda.py importa_voce.py quiz/en/x.json --gemini --trascrivi
python panda.py build.py quiz/en/x.json --formato youtube
Il caricamento NON passa da qui: pubblica.py e' collegato al canale italiano, Panda sta su un altro account Google."""
import os, subprocess, sys
if len(sys.argv) < 2 or "pubblica" in sys.argv[1] or "fabbrica" in sys.argv[1]: sys.exit(__doc__)
e = dict(os.environ, QDI_BRAND="brand-panda.json", QDI_MASCOTTE="assets/brand-panda/mascotte3d", QDI_TESTA="assets/brand-panda/testa", PYTHONIOENCODING="utf-8")
sys.exit(subprocess.run([sys.executable, *sys.argv[1:]], env=e, cwd=os.path.dirname(os.path.abspath(__file__))).returncode)
