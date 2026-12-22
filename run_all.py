"""Cold replay: python -B run_all.py [threads]. No network. Writes outputs/, results.json, figures/ and REPORT.md. prospective/spec.json is an input."""
import os
import runpy
import sys
H = os.path.dirname(os.path.abspath(__file__))
th = sys.argv[1] if len(sys.argv) > 1 else '1'
for s in ('analyze.py', 'figures.py', 'report.py'):
    sys.argv = [s, th]
    runpy.run_path(os.path.join(H, 'scripts', s), run_name='__main__')
with open(os.path.join(H, 'outputs', 'results.json'), 'rb') as a, open(os.path.join(H, 'results.json'), 'wb') as b:
    b.write(a.read())
