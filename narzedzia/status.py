"""Stan procesu projektowego druk3d v2 (7 etapow) z pelna zgodnoscia wsteczna dla v1 (5 krokow).
Jedyna bramka zatwierdzenia Oga: krok koncowy przed drukiem ('ocena_wydanie' w v2 / 'wydanie' w v1).
Stan kazdego projektu jest w projekty/<projekt>/status.md.

  python narzedzia/status.py pokaz <projekt>
  python narzedzia/status.py sprawdz <projekt> <krok>
  python narzedzia/status.py ustaw <projekt> <krok> <stan> [--uwagi "..."]
  python narzedzia/status.py zatwierdz <projekt> <krok> --kto Og [--uwagi "..."]
  python narzedzia/status.py odrzuc <projekt> <krok> --kto Og --uwagi "co poprawic"
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

KROKI_V2 = ["opis", "architektura", "material_fizyka", "model", "polaczenia", "weryfikacja", "ocena_wydanie"]
KROKI_V1 = ["opis", "model", "polaczenia", "ocena", "wydanie"]
KROKI = list(dict.fromkeys(KROKI_V2 + KROKI_V1))

KROKI_TYLKO_V2 = {"architektura", "material_fizyka", "weryfikacja", "ocena_wydanie"}
KROKI_TYLKO_V1 = {"ocena", "wydanie"}

STANY = ["nie rozpoczety", "w pracy", "gotowy", "do zatwierdzenia", "zatwierdzony", "odrzucony"]
NAGLOWEK = "| Krok | Stan | Kto | Data | Uwagi |\n|---|---|---|---|---|\n"


def plik(projekt: str) -> Path:
    root = Path(__file__).resolve().parent.parent
    for baza in ("projekty", "archiwum/projekty"):
        kand = root / baza / projekt / "status.md"
        if kand.exists() or baza == "archiwum/projekty":
            if kand.exists():
                return kand
    return root / "projekty" / projekt / "status.md"


def wykryj_schemat(projekt: str, wymuszony: str | None = None) -> str:
    """Wykrywa schemat statusu projektu ('v1' lub 'v2'). Nowe projekty domyslnie uzywaja 'v2'."""
    if wymuszony in ("v1", "v2"):
        return wymuszony
    p = plik(projekt)
    if p.exists():
        klucze = set()
        for line in p.read_text(encoding="utf-8").splitlines():
            cz = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cz) == 5 and cz[0] and cz[0] != "Krok" and not cz[0].startswith("---"):
                klucze.add(cz[0])
        if klucze & KROKI_TYLKO_V2:
            return "v2"
        if klucze & KROKI_TYLKO_V1:
            return "v1"
    return "v2"


def kroki_dla_schematu(schemat: str) -> list[str]:
    return list(KROKI_V1 if schemat == "v1" else KROKI_V2)


def bramka_dla_schematu(schemat: str) -> str:
    return "wydanie" if schemat == "v1" else "ocena_wydanie"


def czytaj(projekt: str, schemat: str | None = None) -> dict[str, list[str]]:
    sch = wykryj_schemat(projekt, schemat)
    kroki = kroki_dla_schematu(sch)
    p = plik(projekt)
    wiersze: dict[str, list[str]] = {}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            cz = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cz) == 5 and cz[0] in kroki:
                wiersze[cz[0]] = cz
    for k in kroki:
        wiersze.setdefault(k, [k, "nie rozpoczety", "", "", ""])
    return wiersze


def zapisz(projekt: str, wiersze: dict[str, list[str]], historia: str | None = None, schemat: str | None = None) -> None:
    sch = wykryj_schemat(projekt, schemat)
    kroki = kroki_dla_schematu(sch)
    p = plik(projekt)
    stara = ""
    if p.exists() and "## Historia" in p.read_text(encoding="utf-8"):
        stara = p.read_text(encoding="utf-8").split("## Historia", 1)[1].strip("\n")
    tekst = f"# Status: {projekt}\n\n" + NAGLOWEK
    tekst += "".join("| " + " | ".join(wiersze[k]) + " |\n" for k in kroki)
    tekst += "\n## Historia\n\n"
    if stara:
        tekst += stara + "\n"
    if historia:
        tekst += f"- {historia}\n"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(tekst, encoding="utf-8")


def cofnij(w: dict[str, list[str]], i: int, teraz: str, powod: str, kroki: list[str] | None = None) -> None:
    """Zmiana wczesniejszego kroku uniewaznia zatwierdzenie bramki wydania."""
    if kroki is None:
        kroki = list(KROKI_V1 if "wydanie" in w else KROKI_V2)
    gate = "wydanie" if "wydanie" in kroki else "ocena_wydanie"
    for k in kroki[i + 1:]:
        if k == gate and k in w and w[k][1] in ("zatwierdzony", "do zatwierdzenia"):
            w[k] = [k, "w pracy", "", teraz, powod]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("akcja", choices=["pokaz", "sprawdz", "ustaw", "zatwierdz", "odrzuc"])
    ap.add_argument("projekt")
    ap.add_argument("krok", nargs="?", choices=KROKI)
    ap.add_argument("stan", nargs="?", choices=STANY)
    ap.add_argument("--kto", default="")
    ap.add_argument("--uwagi", default="")
    ap.add_argument("--schemat", choices=["v1", "v2"], default=None)
    a = ap.parse_args()

    sch = wykryj_schemat(a.projekt, a.schemat)
    kroki = kroki_dla_schematu(sch)
    gate = bramka_dla_schematu(sch)
    w = czytaj(a.projekt, schemat=sch)
    teraz = dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    if a.akcja == "pokaz":
        for k in kroki:
            print(" | ".join(w[k]))
        return
    if not a.krok:
        sys.exit("Podaj krok: " + ", ".join(kroki))
    if a.krok not in kroki:
        sys.exit(f"Krok '{a.krok}' nie obowiazuje w schemacie {sch} (dostepne: {', '.join(kroki)}).")
    i = kroki.index(a.krok)

    if a.akcja == "sprawdz":
        print(f"OK: mozna zaczac krok '{a.krok}'.")
        return
    if a.akcja == "ustaw":
        if not a.stan:
            sys.exit("Podaj stan: " + ", ".join(STANY))
        if a.stan in ("zatwierdzony", "odrzucony") or (a.stan == "do zatwierdzenia" and a.krok != gate):
            sys.exit("Do tego sluza akcje 'zatwierdz' / 'odrzuc' (lub 'do zatwierdzenia' tylko dla bramki wydania).")
        w[a.krok] = [a.krok, a.stan, "", teraz, a.uwagi]
        cofnij(w, i, teraz, f"cofniete: krok {a.krok} wrocil do stanu '{a.stan}'", kroki=kroki)
        zapisz(a.projekt, w, f"{teraz} {a.krok}: {a.stan}. {a.uwagi}".strip(), schemat=sch)
    elif a.akcja in ("zatwierdz", "odrzuc"):
        if not a.kto:
            sys.exit("Podaj --kto (osoba, ktora zatwierdza/odrzuca).")
        if w[a.krok][1] != "do zatwierdzenia":
            sys.exit(f"Krok '{a.krok}' ma stan '{w[a.krok][1]}', a nie 'do zatwierdzenia'.")
        stan = "zatwierdzony" if a.akcja == "zatwierdz" else "odrzucony"
        w[a.krok] = [a.krok, stan, a.kto, teraz, a.uwagi]
        if stan == "odrzucony":
            cofnij(w, i, teraz, f"cofniete po odrzuceniu kroku {a.krok}", kroki=kroki)
        zapisz(a.projekt, w, f"{teraz} {a.krok}: {stan} przez {a.kto}. {a.uwagi}".strip(), schemat=sch)
    print(" | ".join(w[a.krok]))


if __name__ == "__main__":
    main()
