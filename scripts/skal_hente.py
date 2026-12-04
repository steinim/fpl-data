#!/usr/bin/env python3
"""Portvakt for planlagte kjoringer.

GitHub dropper og forsinker planlagte kjoringer (nov-des 2026: 1 av 4 per dogn,
1,5-3 t forsinket). Workflowen forsoker derfor hver halvtime, og dette skriptet
avgjor om en henting faktisk trengs, slik at git-historikken ikke fylles opp.

Hent hvis ett av vilkarene holder (alle tider UTC):
  1. Prisendringer: klokka er over 01:35 og forrige henting var for 01:35 i dag.
  2. Kampvindu fre-man 11-23: forrige henting er eldre enn 100 minutter.
  3. Ellers: forrige henting er eldre enn 5 timer 30 minutter.

Skriver "hent=true|false" til $GITHUB_OUTPUT og en begrunnelse til stdout.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

PRIS = (1, 35)
KAMPDAGER = {4, 5, 6, 0}  # fre, lor, son, man (weekday())
KAMPTIMER = range(11, 24)
KAMP_ALDER = timedelta(minutes=100)
VANLIG_ALDER = timedelta(hours=5, minutes=30)


def avgjor(naa, sist):
    if sist is None:
        return True, "ingen tidligere henting"
    alder = naa - sist
    pris = naa.replace(hour=PRIS[0], minute=PRIS[1], second=0, microsecond=0)
    if naa >= pris and sist < pris:
        return True, f"prisendring: forrige henting {sist:%d.%m %H:%M} er for {pris:%H:%M}"
    if naa.weekday() in KAMPDAGER and naa.hour in KAMPTIMER and alder >= KAMP_ALDER:
        return True, f"kampvindu, alder {alder}"
    if alder >= VANLIG_ALDER:
        return True, f"alder {alder}"
    return False, f"fersk nok, alder {alder}"


def main():
    sti = sys.argv[1] if len(sys.argv) > 1 else "data/snapshot.json"
    try:
        with open(sti) as f:
            sist = datetime.fromisoformat(json.load(f)["fetched_at"])
    except (OSError, KeyError, ValueError):
        sist = None
    hent, grunn = avgjor(datetime.now(timezone.utc), sist)
    print(f"hent={hent}: {grunn}")
    ut = os.environ.get("GITHUB_OUTPUT")
    if ut:
        with open(ut, "a") as f:
            f.write(f"hent={'true' if hent else 'false'}\n")


if __name__ == "__main__":
    main()
