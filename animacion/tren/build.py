#!/usr/bin/env python3
"""Assembles tren.html from parts/ (head, starter drawing library, film, score)
and the narration's word timings (timing.json)."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
P = lambda n: open(os.path.join(here, 'parts', n), encoding='utf8').read()
d = json.load(open(os.path.join(here, 'timing.json'), encoding='utf8'))
words = 'const WORDS = ' + json.dumps([[[w['w'], w['s'], w['e']] for w in l['words']] for l in d['lines']], ensure_ascii=False, separators=(',', ':')) + ';'
open(os.path.join(here, 'tren.html'), 'w', encoding='utf8').write(P('head.js') + '\n' + P('lib.js') + '\n' + P('film.js').replace('/*WORDS*/', words) + '\n' + P('score.js'))
print('tren.html')
