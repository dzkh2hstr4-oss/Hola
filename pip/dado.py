"""Tirada real y única de cada episodio. Uso: python dado.py N. Si ya existe no se repite."""
import json, os, secrets, datetime
import sys
EP = int(sys.argv[1]) if len(sys.argv) > 1 else 1
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'ep{EP:02d}_tirada.json')
if not os.path.exists(p):
    n = secrets.randbelow(6) + 1
    json.dump(dict(episodio=EP, resultado=n, grieta=n == 1, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')), open(p, 'w'), indent=1)
print(open(p).read())
