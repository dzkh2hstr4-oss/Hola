"""Tirada real y única del episodio. Si ya existe no se repite."""
import json, os, secrets, datetime
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep01_tirada.json')
if not os.path.exists(p):
    n = secrets.randbelow(6) + 1
    json.dump(dict(episodio=1, resultado=n, grieta=n == 1, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')), open(p, 'w'), indent=1)
print(open(p).read())
