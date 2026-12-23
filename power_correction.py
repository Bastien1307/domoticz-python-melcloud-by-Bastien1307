#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corrections de puissance (par mode) et d'énergie (par clim).

Deux usages :
  - importé par plugin.py, qui applique la correction ;
  - lancé à la main pour créer ou modifier le fichier de réglages :
        python3 power_correction.py

Puissance publiée = puissance annoncée x facteur - décalage (jamais sous 0 W).
Elle ne concerne que la puissance (W) du groupe extérieur.

Énergie : section facultative "energy", un coefficient par clim (nom ou adresse
MAC), appliqué aux seuls nouveaux kWh. Exemple : {"energy": {"Bureau": 5.75}}

Les réglages sont dans power_correction.json, à côté de ce script. Ce fichier
est ignoré par git : une mise à jour du plugin n'y touche pas.
Bibliothèque standard uniquement.
"""
import json
import locale
import math
import os
import sys

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "power_correction.json")

# Clé du fichier -> (libellé anglais, libellé français)
MODES = (
    ("off", "Off (standby)", "Arrêt (veille)"),
    ("heat", "Heating", "Chauffage"),
    ("cool", "Cooling", "Refroidissement"),
    ("dry", "Drying", "Déshumidification"),
    ("fan", "Fan only", "Ventilation seule"),
    ("auto", "Auto", "Auto"),
)
# Modes MELCloud, du plus au moins déterminant pour la consommation du groupe :
# une clim en ventilation ne compte pas si une autre fait tourner le compresseur.
_OP_MODES = ((1, "heat"), (3, "cool"), (2, "dry"), (8, "auto"), (7, "fan"))

FACTOR_MAX = 5.0

# Section des coefficients d'énergie par clim, et coefficient maximum accepté
ENERGY_KEY = "energy"
ENERGY_FACTOR_MAX = 20.0


def group_mode(units):
    """Mode du groupe extérieur, d'après toutes ses clims allumées."""
    active = set()
    for unit in units:
        if unit.get("power") in (True, 1, "1", "True", "true"):
            try:
                active.add(int(unit.get("op_mode")))
            except (TypeError, ValueError):
                pass
    for code, key in _OP_MODES:
        if code in active:
            return key
    return "off"


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError("not a number: {!r}".format(value))
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("not a number: {!r}".format(value))
    return number


def check(data):
    """Valide le contenu du fichier.

    Renvoie ({mode: (décalage, facteur)}, {clim: coefficient d'énergie}). Le
    premier vaut None si le fichier ne contient que des coefficients d'énergie :
    la puissance n'est alors pas réglée par ce fichier.
    """
    if not isinstance(data, dict):
        raise ValueError("a JSON object is expected")
    known = [m[0] for m in MODES]
    out = {}
    for mode, entry in data.items():
        if mode == ENERGY_KEY:
            continue
        if mode not in known:
            raise ValueError("unknown mode {!r}".format(mode))
        if not isinstance(entry, dict):
            raise ValueError("{}: an object is expected".format(mode))
        offset = _number(entry.get("offset", 0))
        factor = _number(entry.get("factor", 1))
        if not 0 < factor <= FACTOR_MAX:
            raise ValueError("{}: factor {} out of range".format(mode, factor))
        out[mode] = (offset, factor)
    energy = {}
    entries = data.get(ENERGY_KEY, {})
    if not isinstance(entries, dict):
        raise ValueError("{}: an object is expected".format(ENERGY_KEY))
    for name, value in entries.items():
        factor = _number(value)
        if not 0 < factor <= ENERGY_FACTOR_MAX:
            raise ValueError("{}: {!r}: factor {} out of range".format(ENERGY_KEY, name, factor))
        energy[name] = factor
    if not out and ENERGY_KEY in data:
        out = None
    return out, energy


def load(path=CONFIG_FILE):
    """Lit le fichier. Lève OSError ou ValueError s'il est absent ou invalide."""
    with open(path, encoding="utf-8") as f:
        return check(json.load(f))


def apply(watts, settings, mode):
    """Puissance corrigée, arrondie à 2 décimales et jamais négative."""
    offset, factor = settings.get(mode, (0.0, 1.0))
    return max(0, round(watts * factor - offset, 2))


def _name_key(name):
    return str(name).strip().casefold()


def _mac_digits(value):
    return "".join(c for c in str(value).lower() if c not in ":-. ")


def matches(key, name, mac):
    """La clé du fichier désigne-t-elle cette clim (nom ou adresse MAC) ?"""
    if name and _name_key(key) == _name_key(name):
        return True
    return bool(mac) and _mac_digits(key) == _mac_digits(mac)


def energy_factor(energy, name, mac):
    """Coefficient d'énergie de cette clim, 1 sans réglage."""
    for key, factor in energy.items():
        if matches(key, name, mac):
            return factor
    return 1.0


def save(settings, energy=None, path=CONFIG_FILE):
    data = {m: {"offset": o, "factor": f} for m, (o, f) in (settings or {}).items()}
    if energy:
        data[ENERGY_KEY] = energy
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)  # le plugin ne lit jamais un fichier à moitié écrit


# ---------------------------------------------------------------- questions --
def _french():
    lang = os.environ.get("LC_ALL") or os.environ.get("LANG") or ""
    if not lang:
        try:
            lang = locale.getlocale()[0] or ""
        except ValueError:
            lang = ""
    return lang.lower().startswith("fr")


def _ask(label, current, valid, error):
    while True:
        raw = input("  {} [{:g}] : ".format(label, current)).strip().replace(",", ".")
        if not raw:
            return current
        try:
            value = _number(raw)
        except ValueError:
            value = None
        if value is not None and valid(value):
            return value
        print("  " + error)


def main():
    fr = _french()

    def t(en, french):
        return french if fr else en

    settings, energy = {}, {}
    if os.path.exists(CONFIG_FILE):
        try:
            settings, energy = load()
            settings = settings or {}
        except (OSError, ValueError) as e:
            print(t("Current file is not readable ({}), starting from scratch.",
                    "Fichier actuel illisible ({}), on repart de zéro.").format(e))
    print(t("Power correction of the outdoor group, per mode.\n"
            "Published power = reported power x factor - offset\n"
            "Press Enter to keep the value between brackets "
            "(offset 0 and factor 1 = no correction).",
            "Correction de puissance du groupe extérieur, par mode.\n"
            "Puissance publiée = puissance annoncée x facteur - décalage\n"
            "Entrée pour garder la valeur entre crochets "
            "(décalage 0 et facteur 1 = aucune correction)."))
    for key, en, french in MODES:
        offset, factor = settings.get(key, (0.0, 1.0))
        print("\n" + t(en, french))
        offset = _ask(t("Offset in W, subtracted", "Décalage en W, retranché"), offset,
                      lambda v: True, t("Please enter a number.", "Entrer un nombre."))
        factor = _ask(t("Factor", "Facteur"), factor, lambda v: 0 < v <= FACTOR_MAX,
                      t("Please enter a number above 0, up to 5.",
                        "Entrer un nombre supérieur à 0, 5 au maximum."))
        settings[key] = (offset, factor)

    print("\n" + t("Energy (kWh) correction, per unit. Only new kWh are multiplied.\n"
                   "Useful when MELCloud's own report shows more than the plugin.",
                   "Correction de l'énergie (kWh), par clim. Seuls les nouveaux kWh sont multipliés.\n"
                   "Utile quand le rapport MELCloud affiche plus que le plugin."))
    error = t("Please enter a number above 0, up to 20.",
              "Entrer un nombre supérieur à 0, 20 au maximum.")

    def valid(v):
        return 0 < v <= ENERGY_FACTOR_MAX

    for name in list(energy):
        energy[name] = _ask(t("{}: factor (1 = none)", "{} : coefficient (1 = aucun)").format(name),
                            energy[name], valid, error)
    while True:
        name = input("  " + t("Unit to add, name or MAC (Enter = done) : ",
                              "Clim à ajouter, nom ou MAC (Entrée = fini) : ")).strip()
        if not name:
            break
        energy[name] = _ask(t("Factor", "Coefficient"), energy.get(name, 1.0), valid, error)
    energy = {n: f for n, f in energy.items() if f != 1}
    save(settings, energy)
    print("\n" + t("Saved in {}\nThe plugin picks it up by itself, no restart needed.",
                   "Enregistré dans {}\nLe plugin le prend en compte tout seul, "
                   "sans redémarrage.").format(CONFIG_FILE))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n-> nothing saved / rien n'a été enregistré")
        sys.exit(1)
