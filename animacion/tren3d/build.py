#!/usr/bin/env python3
"""Assembles tren3d.html: page head, three.js (bundled inline by esbuild: see README), the film
with the narration's word timings (timing.json), and the score."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
P = lambda n: open(os.path.join(here, 'parts', n), encoding='utf8').read()
d = json.load(open(os.path.join(here, 'timing.json'), encoding='utf8'))
words = 'const WORDS = ' + json.dumps([[[w['w'], w['s'], w['e']] for w in l['words']] for l in d['lines']], ensure_ascii=False, separators=(',', ':')) + ';'
film = P('film.js').replace('/*WORDS*/', words).replace('/*DUR*/', str(d['total']))
html = P('head.html').replace('/*THREE*/', P('three.js').replace('</script', '<\\/script')) + film + '\n' + P('score.js')
open(os.path.join(here, 'tren3d.html'), 'w', encoding='utf8').write(html)
print('tren3d.html')
