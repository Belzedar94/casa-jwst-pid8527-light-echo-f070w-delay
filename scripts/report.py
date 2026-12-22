"""REPORT.md from outputs/results.json. Every number in the report comes from {{path*factor:format}} in report_template.md."""
import json
import os
import re
HERE = os.path.dirname(os.path.abspath(__file__))


def look(R, path):
    v = R
    for p in path.split('/'):
        v = v[int(p)] if isinstance(v, list) else v[p]
    return v


def render(R, text=None):
    text = text or open(os.path.join(HERE, 'report_template.md'), encoding='utf-8').read()

    def f(m):
        v = look(R, m.group(1))
        if m.group(2):
            v = v * float(m.group(2))
        out = format(v, m.group(3) or '')
        return out[1:] if re.fullmatch(r'-0(\.0+)?', out) else out
    out = re.sub(r'\{\{([^{}*:]+)(?:\*([\d.e+-]+))?(?::([^{}]*))?\}\}', f, text)
    assert '{{' not in out and '}}' not in out
    return out


if __name__ == '__main__':
    root = os.path.dirname(HERE)
    R = json.load(open(os.path.join(root, 'outputs', 'results.json'), encoding='utf-8'))
    open(os.path.join(root, 'REPORT.md'), 'w', encoding='utf-8', newline='\n').write(render(R))
