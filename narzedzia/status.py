"""Stan procesu (od 6.12.2026 bez bramek zatwierdzen krokow 1-4; jedyna bramka: weryfikacja Oga przed drukiem = krok wydanie). Stan kazdego projektu jest w projekty/<projekt>/status.md.

  python3 narzedzia/status.py pokaz <projekt>
  python3 narzedzia/status.py sprawdz <projekt> <krok>      # czy mozna zaczac krok
  python3 narzedzia/status.py ustaw <projekt> <krok> <stan> [--uwagi "..."]
  python3 narzedzia/status.py zatwierdz <projekt> <krok> --kto Og [--uwagi "..."]
  python3 narzedzia/status.py odrzuc <projekt> <krok> --kto Og --uwagi "co poprawic"

Kroki 1-4: stan "gotowy" (bez zatwierdzania). Krok wydanie: "do zatwierdzenia" -> "zatwierdzony" TYLKO po wyraznym "zatwierdzam" Oga (weryfikacja przed drukiem).
"""
import argparse
import datetime as dt
import sys
from pathlib import Path

KROKI = ["opis", "model", "polaczenia", "ocena", "wydanie"]
STANY = ["nie rozpoczety", "w pracy", "gotowy", "do zatwierdzenia", "zatwierdzony", "odrzucony"]
NAGLOWEK = "| Krok | Stan | Kto | Data | Uwagi |\n|---|---|---|---|---|\n"


def plik(projekt):
    return Path(__file__).resolve().parent.parent / "projekty" / projekt / "status.md"


def czytaj(projekt):
    p = plik(projekt)
    wiersze = {}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            cz = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cz) == 5 and cz[0] in KROKI:
                wiersze[cz[0]] = cz
    for k in KROKI:
        wiersze.setdefault(k, [k, "nie rozpoczety", "", "", ""])
    return wiersze


def zapisz(projekt, wiersze, historia=None):
    p = plik(projekt)
    stara = ""
    if p.exists() and "## Historia" in p.read_text(encoding="utf-8"):
        stara = p.read_text(encoding="utf-8").split("## Historia", 1)[1].strip("\n")
    tekst = f"# Status: {projekt}\n\n" + NAGLOWEK
    tekst += "".join("| " + " | ".join(wiersze[k]) + " |\n" for k in KROKI)
    tekst += "\n## Historia\n\n"
    if stara:
        tekst += stara + "\n"
    if historia:
        tekst += f"- {historia}\n"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(tekst, encoding="utf-8")


def cofnij(w, i, teraz, powod):
    """Zmiana wczesniejszego kroku uniewaznia zatwierdzenia pozniejszych."""
    for k in KROKI[i + 1:]:
        if k == "wydanie" and w[k][1] in ("zatwierdzony", "do zatwierdzenia"):
            w[k] = [k, "w pracy", "", teraz, powod]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("akcja", choices=["pokaz", "sprawdz", "ustaw", "zatwierdz", "odrzuc"])
    ap.add_argument("projekt")
    ap.add_argument("krok", nargs="?", choices=KROKI)
    ap.add_argument("stan", nargs="?", choices=STANY)
    ap.add_argument("--kto", default="")
    ap.add_argument("--uwagi", default="")
    a = ap.parse_args()
    w = czytaj(a.projekt)
    teraz = dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    if a.akcja == "pokaz":
        for k in KROKI:
            print(" | ".join(w[k]))
        return
    if not a.krok:
        sys.exit("Podaj krok: " + ", ".join(KROKI))
    i = KROKI.index(a.krok)

    if a.akcja == "sprawdz":
        # bez bramek miedzy krokami; tylko zatwierdzenie wydania wymaga Oga (wykonuje je zatwierdz)
        print(f"OK: mozna zaczac krok '{a.krok}'.")
        return
    if a.akcja == "ustaw":
        if a.stan in ("zatwierdzony", "odrzucony") or (a.stan == "do zatwierdzenia" and a.krok != "wydanie"):
            sys.exit("Do tego sluza akcje 'zatwierdz' / 'odrzuc'.")
        w[a.krok] = [a.krok, a.stan, "", teraz, a.uwagi]
        cofnij(w, i, teraz, f"cofniete: krok {a.krok} wrocil do stanu '{a.stan}'")
        zapisz(a.projekt, w, f"{teraz} {a.krok}: {a.stan}. {a.uwagi}".strip())
    elif a.akcja in ("zatwierdz", "odrzuc"):
        if not a.kto:
            sys.exit("Podaj --kto (osoba, ktora zatwierdza/odrzuca).")
        if w[a.krok][1] != "do zatwierdzenia":
            sys.exit(f"Krok '{a.krok}' ma stan '{w[a.krok][1]}', a nie 'do zatwierdzenia'.")
        stan = "zatwierdzony" if a.akcja == "zatwierdz" else "odrzucony"
        w[a.krok] = [a.krok, stan, a.kto, teraz, a.uwagi]
        if stan == "odrzucony":
            cofnij(w, i, teraz, f"cofniete po odrzuceniu kroku {a.krok}")
        zapisz(a.projekt, w, f"{teraz} {a.krok}: {stan} przez {a.kto}. {a.uwagi}".strip())
    print(" | ".join(w[a.krok]))


if __name__ == "__main__":
    main()
