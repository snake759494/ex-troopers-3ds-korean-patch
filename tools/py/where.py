# -*- coding: utf-8 -*-
import sys; sys.argv = ['x', '0', '0', '0']
src = open('scripts/nav.py', encoding='utf-8').read().split('tx, ty =')[0]
exec(src)
p, rd, a = radar(); print(p)
