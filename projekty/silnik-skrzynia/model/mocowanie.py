"""Mocowanie skrzyni do silnika (v0.2): tuleja wejsciowa z zapasem wcisniecia + laczka podstaw.
Nie zmienia plikow silnika: nadpisuje stale i czesci w zaladowanych modulach (patch w pamieci), wiec zespol.py/sprawdz_wydech dzialaja na nowym ukladzie.

Zapas wcisniecia: gniazdo preta Ø8 w tulei ma 13 mm wcisku + kieszen 4 mm (kieszen Ø9, bez wcisku), wiec pret wystajacy z sciany skrzyni
13 mm moze byc o 4 mm dluzszy/krotszy i tuleja nadal siada na scianie. Tuleja dluzsza o 4 mm (47), cala skrzynia (+ plyta dzwonu) przesunieta o 4 mm w -X.
Laczka podstaw: plytka 3 mm na gornej plaszczyznie podstawy skrzyni i plyty dzwonu (klejona/na kolki 4x10), spina je w jedna podstawe.
"""
import math

ZAPAS = 4.0
GAP_TUL = 0.3        # luz miedzy tylem tulei a sciana skrzyni
BR_T = 3.0           # grubosc laczki
BR_OV = 5.0           # zakladka na kazda podstawe (mm); podstawa skrzyni wystaje 6 mm przed sciane


def patch(m12):
    """m12: modul generuj silnika v12 (zaladowany). Idempotentne."""
    if getattr(m12, "_MOC", False):
        return
    f, g1 = m12.f, m12.g1
    m12.TUL_L = 43.0 + ZAPAS
    m12.X_TUL0 = m12.X_TUL1 - m12.TUL_L
    m12.X_GB0 = m12.X_TUL0 - 8.0 - GAP_TUL
    m12.X_GB_END = m12.X_GB0 + 14.0

    def part_sleeve():
        L, P, H = m12.TUL_L, m12.TUL_PRESS, m12.TUL_HEX
        return "\n".join([
            f'tuleja_wejsciowa = cyl(10, {f(L)}, segs=64, z0=0)',
            f'  | cut(cyl(4.0, {f(P + 0.01)}, segs=48, z0=-0.01))',
            f'  | cut(cyl(4.5, {f(ZAPAS + 0.01)}, segs=48, z0={f(P)}))',
            f'  | cut(cyl({f(m12.HEXR(8.2))}, {f(H + 0.01)}, segs=6, z0={f(L - H)}))',
            f'  | {g1.PLA1}'])
    m12.part_sleeve = part_sleeve
    m12._MOC = True


def part_bridge(m12):
    """laczka podstaw: plytka na gornej plaszczyznie (z = stol+8), obejmuje styk podstawy skrzyni i plyty dzwonu."""
    f = m12.f
    xs = m12.X_GB_END          # styk
    x0, x1 = xs - BR_OV, xs + BR_OV
    z0 = m12.TABLE_Z + 8.0
    return "\n".join([
        f'laczka_podstaw = box({f(x1 - x0)}, 80, {f(BR_T)}, at=({f((x0 + x1) / 2)}, 0, {f(z0 + BR_T / 2)}))',
        f'  | bevel(vertical, 3, segs=3)',
        f'  | {m12.g1.PLA1}'])
