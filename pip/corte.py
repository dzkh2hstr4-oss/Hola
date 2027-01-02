"""Montaje del episodio: qué fotogramas se usan y en qué orden (900+ = gancho)."""
q = lambda a, b, s=1: list(range(a, b, s))
CORTE = (q(900, 924) + q(56, 70, 2) + [70, 71, 72] + q(74, 87, 2) + q(87, 92)          # gancho, alivio, aspiración
         + [f for f in q(92, 126) if f not in (103, 107, 111, 115, 119, 123)]            # estornudo y vuelo
         + q(126, 138) + q(138, 161, 2) + q(161, 177, 2) + q(177, 182)                    # caracol
         + q(182, 196) + q(196, 210, 2) + q(210, 230) + [231, 234, 238, 242]              # caída y dado
         + q(244, 263) + q(264, 291, 3) + q(292, 317, 2) + q(317, 324))                   # gigante y bucle
def idx(f):
    """Posición en el montaje del primer fotograma usado >= f."""
    return min(i for i, x in enumerate(CORTE) if x < 900 and x >= f) if f < 324 else len(CORTE)
if __name__ == '__main__':
    import sys, os
    a, b = sys.argv[1:3]; os.makedirs(b, exist_ok=True)
    for i, f in enumerate(CORTE): os.symlink(os.path.join(os.path.abspath(a), f'{f:04d}.png'), os.path.join(b, f'{i:04d}.png'))
