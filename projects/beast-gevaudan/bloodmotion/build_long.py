#!/usr/bin/env python3
"""Generate deterministic caption/chapter data + mixer config for the long-form
bloodmotion rubber-hose film from the real VO chapter timings and English script.

No invented facts: every caption is a verbatim phrase from
projects/beast-gevaudan/scripts/01-beast-gevaudan-en.md, timed proportionally
to spoken word count inside each exact VO section window.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, '..', '..', '..'))
CH = json.load(open(sys.argv[1], encoding='utf-8'))
SCRIPT = open(os.path.join(REPO, 'projects', 'beast-gevaudan', 'scripts', '01-beast-gevaudan-en.md'), encoding='utf-8').read()

# Section bodies are the 10 blocks in "2) VO copy-paste version"
blocks = re.findall(r'^\[[a-z]+\]\s+(.+)$', SCRIPT, re.M)
assert len(blocks) == 10, 'expected 10 VO sections, got %d' % len(blocks)
sections = CH['sections']
assert len(sections) == 10


def split_caps(text, target=66, maxlen=84):
    """Split into readable, verbatim phrases at sentence/clause boundaries."""
    # sentence boundaries
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    chunks = []
    for p in parts:
        if len(p) <= maxlen:
            chunks.append(p)
            continue
        # split long sentences at commas / semicolons / colons
        sub = re.split(r'(?<=[,;:])\s+', p)
        cur = ''
        for s in sub:
            if cur and len(cur) + 1 + len(s) > target:
                chunks.append(cur.strip())
                cur = s
            else:
                cur = (cur + ' ' + s).strip()
        if cur:
            chunks.append(cur.strip())
    # hard-split any remaining overlong chunk on word boundary
    out = []
    for c in chunks:
        while len(c) > maxlen:
            k = c.rfind(' ', 0, maxlen)
            if k < 30:
                k = maxlen
            out.append(c[:k].strip())
            c = c[k:].strip()
        if c:
            out.append(c)
    # merge tiny lead-ins into following chunk
    merged = []
    for c in out:
        if merged and len(merged[-1]) + 1 + len(c) <= target and len(merged[-1]) < 34:
            merged[-1] += ' ' + c
        else:
            merged.append(c)
    return merged


def weight(s):
    return len(re.findall(r"[A-Za-z0-9'’-]+", s)) + 0.35 * s.count(',') + 0.6 * s.count('.') + 0.6 * s.count('?')


caps = []
for i, (sec, body) in enumerate(zip(sections, blocks)):
    a = float(sec['start'])
    b = float(sec['end'])
    chunks = split_caps(body)
    ws = [weight(c) for c in chunks]
    tot = sum(ws)
    # use a smallLead-in offset and leave a short breath at section end
    span = max(0.5, (b - a) - 0.12)
    cur = a + 0.04
    for j, (c, w) in enumerate(zip(chunks, ws)):
        d = span * w / tot
        ca = cur
        cb = (b - 0.06) if j == len(chunks) - 1 else cur + d
        caps.append({'a': round(ca, 3), 'b': round(cb, 3), 't': c, 's': i})
        cur = cb
    # merge any caption shorter than 1.15 s into its neighbour within the same section
    merged = []
    for c in caps[-len(chunks):]:
        if merged and (c['b'] - c['a'] < 1.15 or merged[-1]['b'] - merged[-1]['a'] < 1.15):
            if len(merged[-1]['t']) + 1 + len(c['t']) <= 110:
                merged[-1]['t'] += ' ' + c['t']
                merged[-1]['b'] = c['b']
                continue
        merged.append(dict(c))
    caps[-len(chunks):] = merged

cuts = [0.0] + [round((sections[i]['end'] + sections[i + 1]['start']) / 2, 3) for i in range(9)] + [float(CH['total_seconds'])]
chapters = [{'a': cuts[i], 'b': cuts[i + 1], 'n': s['n'], 'title': s['name']}
            for i, s in enumerate(sections)]
data = {'duration': float(CH['total_seconds']), 'voice': CH['voice'], 'speed': CH['speed'],
        'words': CH['words'], 'chapters': chapters, 'caps': caps}
with open(os.path.join(ROOT, 'film-long', 'data.js'), 'w', encoding='utf-8') as f:
    f.write('var FILM = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
with open(os.path.join(ROOT, 'long_audio.json'), 'w', encoding='utf-8') as f:
    json.dump({'duration': float(CH['total_seconds']), 'cuts': cuts, 'cues': []}, f, indent=1)
print('chapters', len(chapters), 'captions', len(caps), 'cuts', cuts)
print('longest caption', max(len(c['t']) for c in caps), 'chars')
print('shortest caption duration', round(min(c['b'] - c['a'] for c in caps), 2), 's')
