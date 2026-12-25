"""Beats 0-7."""
from show import *
def hook(S, b, u):
    S.moose(m_sit(b), TH); [S.fish(i, f_rock(b), p) for i, p in enumerate(((-1.55, -.3), (0, -1.2), (1.55, -.3)))]
    S.floppers('hook', keep=[(0, -1.2, 1.), (-1.6, -.3, .9), (1.6, -.3, .9)]); return (0, -7.6 + .25 * u, 1.75), (0, 3, 2.75), 36
SHOTS = [(0, 4, hook)]
