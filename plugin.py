# MELCloud Plugin
# Author: Gysmo/schurgan/Dalonsic/ChatGPT/Claude/Bastien1307, 07.2026
# Version: 2.2.20
#
# Release Notes:
# v2.2.20 : Coefficient d'énergie par clim (section "energy" de
#          power_correction.json), appliqué aux seuls nouveaux kWh. Pour les
#          clims dont le compteur brut est inférieur au rapport MELCloud
#          (EnergyCorrectionActive = True).
# v2.2.19 : Cache (unités, IP, repères de compteurs) encodé en base64 : Domoticz
#          avant 2026.2 n'échappe pas les guillemets et ne pouvait pas le
#          relire ("JSONtoPython Parse Error"). Un cache abîmé est réécrit.
# v2.2.18 : Correction de puissance du groupe extérieur réglable par mode
#          (décalage + facteur), dans power_correction.json. Le fichier se crée
#          avec "python3 power_correction.py" et survit aux mises à jour.
#          Corrige aussi un plantage des compteurs quand la couche locale ne
#          se charge pas (régression de la 2.2.17).
# v2.2.17 : Mode "local seul" (Mode2=local) : aucune connexion au cloud, jamais.
#          Les clims sont trouvées en cherchant leurs adaptateurs WiFi sur le
#          réseau (un tour complet au démarrage, puis toutes les heures tant
#          qu'aucune n'est trouvée). Email et mot de passe deviennent
#          facultatifs. Une clim trouvée ainsi reçoit un nom par défaut
#          ("Clim" + fin de sa MAC), son propre groupe extérieur, et n'a ni
#          secours cloud ni mode vacances.
# v2.2.16 : Mode vacances MELCloud : un interrupteur "Mode vacances" par
#          bâtiment (plage d'Unit 190+). Marche = mode vacances activé tout de
#          suite, fin fixée à un an (MELCloud exige une date de fin) ; Arrêt =
#          mode vacances coupé. Fonction CLOUD seule (aucun équivalent local) :
#          refusée quand le cloud est coupé (Mode2=off). L'état est relu dans
#          ListDevices à la découverte et à chaque rafraîchissement d'énergie,
#          pour suivre un changement fait depuis l'appli MELCloud.
# v2.2.15 : Température extérieure : on ne juge plus la valeur mais la SITUATION.
#          La mesure n'est retenue que si le compresseur tourne (unité allumée,
#          mode autre que ventilation seule). Motif : la valeur d'absence dépend
#          du modèle, -63,5 sur MFZ-KT25VG/MSZ-AY35VGK mais 0 sur MSZ-LN25VG2, et
#          0 °C passe évidemment tout filtre de plausibilité. Hors compresseur, la
#          dernière valeur connue est conservée (Domoticz n'a pas d'état inconnu).
# v2.2.14 : Température extérieure : filtre de plausibilité (-40..60 °C). Le
#          décodeur ne neutralisait que la sentinelle -64 exactement, alors que
#          des unités rendent -63,5 quand la valeur est indisponible : le device
#          affichait -63,5 °C. Appliqué au local ET au cloud.
# v2.2.13 : CORRECTIF de la 2.2.12. La température extérieure visait la plage
#          d'Unit 200+, déjà occupée par les verrous télécommande
#          (LOCK_UNIT_BASE) : le device n'était pas créé et la température
#          était écrite par-dessus le sélecteur de verrou de la 1re clim.
#          Plage déplacée en 170+, et garde-fou : on n'écrit plus que dans un
#          device de type Température.
# v2.2.12 : Température extérieure remontée dans un device par groupe extérieur
#          (plage d'Unit 200+, comme les compteurs, pour ne décaler aucune
#          installation existante). Source locale en priorité (capteur du groupe
#          relayé par l'unité intérieure, exposé par melcloud_local.poll()), repli
#          sur OutdoorTemperature côté cloud. Aucune valeur écrite tant qu'aucune
#          unité n'en rend une. Correction annexe : la puissance corrigée par
#          OUTDOOR_POWER_OFFSET_W est arrondie à deux décimales (l'offset accepte
#          les décimales, ex. 13.25).
# v2.2.11 : Le sélecteur ne revient plus en arrière après une commande locale. Le
#          compte à rebours de l'interrogation locale tournait seul : une commande
#          envoyée juste avant son échéance était relue avant que l'adaptateur ait
#          appliqué le changement, et l'ANCIEN état était réécrit par-dessus le
#          device. Toute commande locale acceptée repousse désormais la relecture
#          d'un cycle complet.
# v2.2.10 : Correction de puissance du groupe extérieur : nouvelle constante
#          OUTDOOR_POWER_OFFSET_W (0 par défaut, donc aucun changement de
#          comportement), retranchée au total publié pour le groupe extérieur.
#          Répond à un écart CONSTANT observé entre la somme annoncée par les
#          unités intérieures et un vrai compteur d'énergie (~13-14 W à l'arrêt
#          comme en marche, mesuré sur un MXZ-2F42VF3 avec compteur ABB MID).
#          Réglage manuel dans le code, non exposé dans la page matériel tant
#          que la piste n'est pas validée. Ne corrige que la puissance, pas le
#          cumul kWh.
# v2.2.9 : Textes destinés à l'utilisateur : plus rien en français fixe. Le device
#          « Unit Infos » écrivait « Commande locale à … » en dur, alors que sa
#          voisine « Prochaine synchro à … » suivait bien la langue (Mode3) ; deux
#          libellés de paramètres (Mode4, Mode5) étaient également restés en
#          français. Les LOGS, eux, restent en français : c'est un choix assumé,
#          ils servent au diagnostic et une seule langue évite d'avoir à deviner
#          ce que l'utilisateur a vu. Renommage des modes : le sélecteur passe de
#          « Off|Warm|Cold|Vent|Dry|Auto », hérité du plugin d'origine, au
#          vocabulaire MELCloud « Off|Heating|Cooling|Fan|Drying|Auto ». Comme un
#          device existant n'est jamais recréé, une migration ciblée met à jour
#          les libellés des sélecteurs Mode en place — uniquement ceux qui portent
#          encore les libellés d'origine, un sélecteur personnalisé est laissé
#          intact. Seuls les LIBELLÉS changent, les niveaux (0, 10, 20…) et leur
#          ordre sont identiques. En français rien ne bouge : « Warm » était déjà
#          traduit par « Chauffage ».
# v2.2.8 : Compteurs kWh sur multi-split : phase d'OBSERVATION, sans aucun effet
#          sur l'affichage. Le plugin marque désormais quelles unités mesurent
#          réellement leur consommation, et laquelle porte la mesure de tout son
#          groupe extérieur. Marqueurs persistés par MAC, hors du cache des
#          unités (la découverte cloud le reconstruit).
#
# v2.2.7 : Puissance instantanée : une clim devenue injoignable en LAN gardait
#          indéfiniment le dernier watt lu. Le cloud, qui prend le relais, ne
#          fournit pas la puissance : le compteur affichait donc une valeur
#          fausse et crédible, sans aucun signal. Elle est maintenant remise à
#          0 dès que l'unité est déclarée non saine. L'énergie cumulée n'est
#          pas touchée.
#
# v2.2.6 : Version du plugin visible. Elle apparaît désormais dans le nom du
#          plugin (« MELCloud plugin v2.2.6 »), donc dans le type de matériel
#          affiché par Domoticz, et une ligne de journal l'annonce au démarrage.
#          Domoticz n'offre pas de champ de texte en lecture seule dans les
#          paramètres, et les six champs de configuration sont déjà utilisés.
#          Le lien « Wiki URL » pointe désormais vers le dépôt de ce fork et
#          non plus vers la page du wiki Domoticz, qui documente le plugin
#          d'origine.
#
# v2.2.5 : Icônes : correction de la faute « Ocillation » -> « Oscillation » dans
#          les noms de base des 3 icônes de balayage (ClimGaucheDroite,
#          ClimHautBas, ClimVerticale). Les anciennes icônes restent en base chez
#          les installations existantes : elles deviennent orphelines et peuvent
#          être supprimées à la main.
#          Consoles au sol (MFZ*) : la vanne verticale n'a que 4 positions alors
#          que MELCloud expose le même sélecteur 1..5 pour tous les modèles. Le
#          device d'une console est désormais créé avec 6 entrées
#          (1|2|3|4|Swing|Auto). Domoticz ne sachant pas retirer un niveau d'un
#          device existant, les deux géométries coexistent : le mapping est
#          déduit des LevelNames du device réel (_vaneV_levels) au lieu d'être
#          supposé. Sur un sélecteur hérité à 7 entrées, la position 5 est
#          rabattue sur la 4, à l'envoi comme à la lecture (cloud, local,
#          appli Mitsubishi).
# v2.2.4 : Compteurs kWh : correction du total journalier faux dans l'onglet
#          Compteurs (alors que l'onglet Devices affichait le bon total). Le
#          local et le cloud exposent DEUX totalisateurs distincts (le cloud est
#          en retard, l'unité ne pousse ses données à MELCloud que par intervalles ;
#          le local est arrondi à l'hectowatt-heure). Les deux écrivaient dans le
#          même device : chaque relevé cloud faisait RECULER le compteur, ce qui
#          casse le calcul du delta journalier par Domoticz. Désormais : source
#          unique par clim (le LOCAL est prioritaire, le cloud n'alimente que les
#          clims qu'il ne sert pas) et compteur monotone — on n'expose plus un
#          relevé brut mais un cumul auquel on n'ajoute que les progressions de
#          la source active. Un changement de source repose une référence sans
#          produire ni saut ni trou. Garde-fou final : jamais d'écriture inférieure
#          au cumul déjà en base (redémarrage du plugin, clim ajoutée). Une clim
#          sans compteur (0 Wh) n'écrase plus le cumul existant.
# v2.2.3 : Uniformisation COMPLÈTE des préfixes de logs. Chaque ligne annonce
#          désormais sa source/nature : « Cloud : », « Local : », « Cache : »,
#          « Icônes : », « Action : » (commande venue de Domoticz, sens
#          Domoticz->clim) et « Plugin : » (cycle de vie, création de devices,
#          reflets internes). Pour les commandes, la ligne d'ENVOI porte la source
#          réellement utilisée : « Local : commande envoyée … » si le local prend
#          la main, sinon « Cloud : commande envoyée … » (trace de bascule ajoutée,
#          elle manquait). Le gating Internet est rangé sous « Cloud : » (il ne
#          concerne que le cloud). Nettoyage d'un log debug cryptique hérité
#          (« … infos 2. » -> « mise à jour du device N (vanne horizontale) »).
#          Nettoyage de code mort : 2 lignes de code commentées obsolètes
#          supprimées ; callback onNotification (inutilisé) conservé pour la
#          complétude de l'interface mais passé en Debug (préfixe « Plugin : »).
# v2.2.2 : Cohérence des logs : le flux cloud est désormais préfixé « Cloud : »
#          (connexion, découverte bâtiments/zones/étages, liste des unités,
#          énergie, backoff, erreurs HTTP), comme les préfixes « Local : » /
#          « Cache : » / « Icônes : ». Repérage immédiat de la source d'une ligne.
# v2.2.1 : Clarté des logs. Le périmètre de recherche MELCloud n'est plus collé
#          au texte : il est affiché entre guillemets ("Areas"/"Floors"/"Devices",
#          clés brutes de l'API inchangées) — un « 0 climatisation dans "Floors" »
#          est normal, les clims sont dans "Areas". Le log de rechargement du cache
#          ne dit plus « sans cloud » (trompeur : il a lieu à chaque démarrage,
#          avant le cloud) mais « depuis le cache local (démarrage immédiat) ».
#          Typographie française : espace avant « : » dans tous les logs
#          (plugin.py + melcloud_local.py).
# v2.2.0 : Intervalles local/cloud repensés. LOCAL (Mode1) : ajout du pas 5s
#          (interrogation locale ultra-réactive). CLOUD (Mode2) : suppression des
#          pas trop agressifs (1s/5s/10s/20s) qui déclenchaient le throttle
#          MELCloud -> le cloud commence désormais à 1 min (défaut 5 min). Ajout
#          d'une option « Off » sur le cloud (comme le local) : quand Mode2=off,
#          le cloud est utilisé UNE SEULE FOIS au démarrage pour DÉCOUVRIR les
#          clims (liste + adresses MAC), puis devient TOTALEMENT muet — plus
#          aucune requête cloud, y compris l'énergie (ListDevices/30 min). Tout
#          passe alors par le local + le cache. Sans cette découverte initiale,
#          une première installation ne pourrait pas trouver les unités. Si le
#          local ET le cloud sont coupés (Mode1=off + Mode2=off), un avertissement
#          clair est logué au démarrage : après la découverte, plus rien ne se
#          rafraîchit (accepté).
# v2.1.4 : Logs entièrement en français (fixe, indépendant du paramètre Language).
#          Toutes les lignes de log encore anglaises ou mixtes (plugin.py +
#          melcloud_local.py) sont traduites : connexion, découverte des
#          bâtiments/zones/étages, interrogation des unités, commandes, énergie,
#          erreurs HTTP, etc. But : lors d'un dépannage avec un utilisateur
#          étranger, il voit exactement le même texte de log que moi. Les NOMS DE
#          DEVICES (fonction tr()) continuent, eux, de suivre la langue du plugin.
#          Aussi : tous les commentaires de code (allemand/anglais/accents
#          manquants) passés en français correct + dernier log résiduel traduit
#          (résumé "Found N devices in building..." de searchUnits).
# v2.1.3 : Robustesse : si l'utilisateur supprime des devices d'une clim (les
#          autres restant), ils sont maintenant RECRÉÉS automatiquement au lieu
#          de planter onHeartbeat (KeyError). Création des devices rendue
#          idempotente (par unité) + garantie avant chaque sync.
# v2.1.2 : Compat pycryptodome : le paquet Debian/Raspberry Pi apt fournit le
#          module sous 'Cryptodome' (pas 'Crypto') -> la couche locale était
#          désactivée à tort (import Crypto échoue). Pont Cryptodome->Crypto dans
#          melcloud_local avant l'import ; les deux méthodes d'install marchent.
# v2.1.1 : Robustesse de l'intervalle cloud (Mode2) : un champ vide/invalide ne
#          plante plus onStart (int('') -> exception), repli 120s comme Mode1.
# v2.1.0 : Interface créée au runtime traduite en français si Language = Français
#          (noms de devices et libellés des sélecteurs : modes, ventilation,
#          vannes, verrou télécommande, compteurs). Toute autre langue = anglais.
#          Le formulaire de config reste en anglais (labels figés par Domoticz).
# v2.0.0 : Contrôle LOCAL d'abord (adaptateur MAC-577IF-2E via lib vendorée
#          pymitsubishi/), cloud MELCloud en secours. Découverte des IP par MAC
#          (ARP + scan), cache persisté (fonctionne sans internet), température
#          distante par clim (Mode5 : MAC=idx thermomètre) arrondie au pas de 0,5°
#          selon le mode (sup. en froid/sec, inf. en chaud), puissance instantanée
#          réelle dans les compteurs kWh, verrou télécommande (Unit 200+) levé
#          physiquement à l'arrêt du plugin et ré-appliqué au démarrage.
#          Icônes résolues PAR NOM (plus aucun ID en dur) : icônes existantes de
#          l'install si présentes, sinon zips embarqués icons/<Base>.zip (un par
#          icône) via Domoticz.Image ; repli icône standard (7) en dernier recours.
#          Détection console/mural par modèle (MFZ* = console) au lieu du nom.
#          Voir ReleaseNotes.md pour le détail.
# v1.1.0 : Consigne en vrai Thermostat (0,5°), fin du flapping Marche/Arrêt et des
#          crashes SIGABRT, compteurs kWh par clim et par groupe extérieur, GMT
#          Offset supprimé (DST auto), device témoin internet, backoff API.
# v1.0.0 : Endversion, code Optimierung/Säuberung. (schurgan — base de ce fork)
# v0.9.0 : Stabiler JSON-SET, Rate-Limit für UNIT_INFO, Fix Heartbeat / Race Conditions
# v0.8.0 : Heartbeat Interval + Spracheinstellung
# v0.7.9 : Fehlerbeseitigung Zeile 116 und 330
# v0.7.8 : Code optimization
# v0.7.7 : Add test on domoticz dummy
# v0.7.6 : Fix Auto Mode added
# v0.7.5 : Fix somes bugs and improve https connection
# v0.7.4 : Sometimes update fail. Update function sync to avoid this
# v0.7.3 : Add test in login process and give message if there is some errors
# v0.7.2 : Correct bug for onDisconnect, add timeoffset and add update time for last command in switch text
# v0.7.1 : Correct bug with power on and power off
# v0.7   : Use builtin https support to avoid urllib segmentation fault on binaries
# v0.6.1 : Change Update function to not crash with RPI
# v0.6   : Rewrite of the module to be easier to maintain
# v0.5.1 : Problem with device creation
# v0.5   : Upgrade code to be compliant wih new functions
# v0.4   : Search devices in floors, areas and devices
# v0.3   : Add Next Update information, MAC Address  and Serial Number
#          Add Horizontal vane
#          Add Vertival vane
#          Add Room Temp
# v0.2   : Add sync between Domoticz devices and MELCloud devices
#          Usefull if you use your Mitsubishi remote
# v0.1   : Initial release
"""
<plugin key="MELCloud" version="2.2.20" name="MELCloud plugin v2.2.20" author="gysmo schurgan dalonsic ChatGPT Claude Bastien1307" wikilink="https://github.com/Bastien1307/domoticz-python-melcloud" externallink="http://www.melcloud.com">
    <params>
        <param field="Username" label="Email (not needed in local only)" width="200px" required="false" />
        <param field="Password" label="Password" width="200px" required="false" password="true"/>
        <param field="Mode1" label="Refresh interval wifi (local)" width="100px">
            <options>
                <option label="Off (cloud only)" value="off"/>
                <option label="5s" value="5"/>
                <option label="10s" value="10"/>
                <option label="20s" value="20"/>
                <option label="30s (default)" value="30" default="true"/>
                <option label="1m" value="60"/>
                <option label="2m" value="120"/>
                <option label="5m" value="300"/>
            </options>
        </param>
        <param field="Mode5" label="Remote temp (mac=idx,mac=idx — optional)" width="300px" required="false" />
        <param field="Mode2" label="Refresh interval web (cloud)" width="100px">
            <options>
                <option label="Local only (no cloud, LAN search)" value="local"/>
                <option label="Off (discovery at startup, then muted)" value="off"/>
                <option label="1m" value="60"/>
                <option label="2m" value="120"/>
                <option label="5m (default)" value="300" default="true"/>
                <option label="10m" value="600"/>
            </options>
        </param>
        <param field="Mode3" label="Language" width="100px">
            <options>
                <option label="English"     value="0" default="true"/>
                <option label="Български"   value="1"/>
                <option label="Čeština"     value="2"/>
                <option label="Dansk"       value="3"/>
                <option label="Deutsch"     value="4"/>
                <option label="Eesti"       value="5"/>
                <option label="Español"     value="6"/>
                <option label="Français"    value="7"/>
                <option label="Հայերեն"     value="8"/>
                <option label="Latviešu"    value="9"/>
                <option label="Lietuvių"    value="10"/>
                <option label="Magyar"      value="11"/>
                <option label="Nederlands"  value="12"/>
                <option label="Norwegian"   value="13"/>
                <option label="Polski"      value="14"/>
                <option label="Português"   value="15"/>
                <option label="Русский"     value="16"/>
                <option label="Suomi"       value="17"/>
                <option label="Svenska"     value="18"/>
                <option label="Italiano"    value="19"/>
                <option label="Українська"  value="20"/>
                <option label="Türkçe"      value="21"/>
                <option label="Ελληνικά"    value="22"/>
                <option label="Hrvatski"    value="23"/>
                <option label="Română"      value="24"/>
                <option label="Slovenščina" value="25"/>
            </options>
        </param>
        <param field="Mode6" label="Debug" width="150px">
            <options>
                <option label="None" value="0"  default="true" />
                <option label="Python Only" value="2"/>
                <option label="Basic Debugging" value="62"/>
                <option label="Basic+Messages" value="126"/>
                <option label="Connections Only" value="16"/>
                <option label="Connections+Python" value="18"/>
                <option label="Connections+Queue" value="144"/>
                <option label="All" value="-1"/>
            </options>
        </param>
        <param field="Mode4" label="Domoticz IDX of the device testing the Internet connection (optional)" width="200px" required="false" />
    </params>
</plugin>
"""

import base64
import math
import os
import sys
import time
import json
from datetime import datetime, timezone
import Domoticz

# Version du plugin, annoncée dans le journal au démarrage. Elle est aussi
# écrite en dur dans l'en-tête XML ci-dessus (attributs version et name) :
# Domoticz lit ce bloc comme du texte, aucune variable n'y est interprétée.
# Les trois doivent donc être mises à jour ensemble à chaque publication.
PLUGIN_VERSION = "2.2.20"

# Couche locale : le dossier du plugin doit être dans sys.path pour importer
# melcloud_local.py et la lib vendorée pymitsubishi/ (voir VENDORED.txt).
_PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
if _PLUGIN_DIR not in sys.path:
    sys.path.insert(0, _PLUGIN_DIR)
try:
    import melcloud_local
except Exception as _e:  # ne doit jamais empêcher le mode cloud de fonctionner
    melcloud_local = None
    _MELCLOUD_LOCAL_IMPORT_ERROR = str(_e)
import power_correction


# ---------------------------------------------------------------------------
# Traduction de l'interface créée au RUNTIME (noms de devices + libellés des
# sélecteurs). Le paramètre Language (Mode3) vaut "7" pour le français ; toute
# autre langue retombe sur l'anglais. Les chaînes ci-dessous sont l'anglais
# « source » ; on n'y touche que si Mode3 == français. NB : ceci ne concerne
# que la CRÉATION des devices — Domoticz ne renomme jamais un device existant,
# et la logique interne (onCommand) n'utilise jamais ces libellés (dispatch par
# numéro d'unité et index de niveau), donc traduire ici est sans risque.
_FR = "7"

# Libellés entiers (noms de devices).
_TR_LABEL = {
    "Mode": "Mode",
    "Fan": "Ventilation",
    "Temp": "Consigne",
    "Vane Horizontal": "Vanne horizontale",
    "Vane Vertical": "Vanne verticale",
    "Room Temp": "Temp. pièce",
    "Unit Infos": "Infos unité",
    "Remote lock": "Verrou télécommande",
    "Consumption": "Consommation",
    "Outdoor group": "Groupe ext.",
    "Outdoor temp": "Temp. extérieure",
    "Holiday mode": "Mode vacances",
}

# Jetons de niveaux (chaînes « a|b|c » des Selector Switch). Un jeton absent de
# la table (ex. les chiffres de vanne) est laissé tel quel.
_TR_LEVEL = {
    "Off": "Arrêt", "Heating": "Chauffage", "Cooling": "Refroidissement",
    "Fan": "Ventilation", "Drying": "Séchage", "Auto": "Auto",
    # Anciens jetons du sélecteur Mode (plugin d'origine), gardés pour que les
    # devices non encore migrés restent traduits.
    "Warm": "Chauffage", "Cold": "Refroidissement",
    "Vent": "Ventilation", "Dry": "Séchage",
    "Level1": "Vitesse1", "Level2": "Vitesse2", "Level3": "Vitesse3",
    "Level4": "Vitesse4", "Level5": "Vitesse5", "Silence": "Silence",
    "Swing": "Oscillation",
    "Unlocked": "Déverrouillé", "Power": "Power", "Mode": "Mode",
    "Temperature": "Température", "All": "Tout",
}


def _is_french():
    try:
        return Parameters.get("Mode3") == _FR
    except Exception:
        return False


def tr(label):
    """Traduit un libellé entier (nom de device) si la langue est le français."""
    return _TR_LABEL.get(label, label) if _is_french() else label


def tr_levels(levels):
    """Traduit une chaîne de niveaux « a|b|c » jeton par jeton, français seul."""
    if not _is_french():
        return levels
    return "|".join(_TR_LEVEL.get(tok, tok) for tok in levels.split("|"))


class BasePlugin:

    melcloud_conn = None
    melcloud_baseurl = "app.melcloud.com"
    melcloud_port = "443"
    melcloud_key = None
    melcloud_state = "Not Ready"

    melcloud_urls = {}
    melcloud_urls["login"] = "/Mitsubishi.Wifi.Client/Login/ClientLogin"
    melcloud_urls["list_unit"] = "/Mitsubishi.Wifi.Client/User/ListDevices"
    melcloud_urls["set_unit"] = "/Mitsubishi.Wifi.Client/Device/SetAta"
    melcloud_urls["unit_info"] = "/Mitsubishi.Wifi.Client/Device/Get"
    melcloud_urls["holiday_set"] = "/Mitsubishi.Wifi.Client/HolidayMode/Update"

    list_units = []
    energy_flags = {}
    group_offsets = {}
    power_settings = None
    power_stamp = None
    dict_devices = {}

    list_switchs = []
    list_switchs.append({"id": 1, "name": "Mode", "typename": "Selector Switch",
                         "image": 16, "levels": "Off|Heating|Cooling|Fan|Drying|Auto"})
    list_switchs.append({"id": 2, "name": "Fan", "typename": "Selector Switch",
                         "image": 7, "levels": "Level1|Level2|Level3|Level4|Level5|Auto|Silence"})
    list_switchs.append({"id": 3, "name": "Temp", "typename": "Thermostat"})
    list_switchs.append({"id": 4, "name": "Vane Horizontal", "typename": "Selector Switch",
                         "image": 7, "levels": "1|2|3|4|5|Swing|Auto"})
    list_switchs.append({"id": 5, "name": "Vane Vertical", "typename": "Selector Switch",
                         "image": 7, "levels": "1|2|3|4|5|Swing|Auto"})
    list_switchs.append({"id": 6, "name": "Room Temp", "typename": "Temperature"})
    list_switchs.append({"id": 7, "name": "Unit Infos", "typename": "Text"})

    domoticz_levels = {}
    domoticz_levels["mode"] = {"0": 0, "10": 1, "20": 3, "30": 7, "40": 2, "50": 8}
    domoticz_levels["mode_pic"] = {"0": 9, "10": 15, "20": 16, "30": 7, "40": 11, "50": 9}
    domoticz_levels["fan"] = {"0": 1, "10": 2, "20": 3, "30": 4, "40": 5, "50": 0, "60": 1}
    domoticz_levels["vaneH"] = {"0": 1, "10": 2, "20": 3, "30": 4, "40": 5, "50": 12, "60": 0}
    # Pas de table "vaneV" ici : le sélecteur de vanne verticale n'a pas la même
    # géométrie pour tous les modèles (console au sol = 4 positions), le mapping
    # est donc calculé par unité — voir _vaneV_levels().
    # Icônes fan/vanes : AUCUN ID en dur — résolus PAR NOM depuis le pack
    # embarqué <Base>.zip (un par icône) par _ensure_icons() à chaque démarrage
    # (Images[base].ID, voir ICON_BASES). Valeur 7 = icône standard Domoticz,
    # repli visible si le pack n'a pas pu être chargé (message dans le log).
    # vaneVConsole_pic = variante CONSOLE AU SOL (modèles MFZ*). Ces deux tables
    # ne servent plus qu'à faire charger les zips par _ensure_icons() : l'icône
    # de vanne verticale est résolue par nom, à la volée, par _vaneV_icon_id().
    domoticz_levels["fan_pic"] = {"0": 7, "10": 7, "20": 7, "30": 7, "40": 7, "50": 7}
    domoticz_levels["vaneH_pic"] = {"0": 7, "10": 7, "20": 7, "30": 7, "40": 7, "50": 7, "60": 7}
    domoticz_levels["vaneV_pic"] = {"0": 7, "10": 7, "20": 7, "30": 7, "40": 7, "50": 7, "60": 7}
    domoticz_levels["vaneVConsole_pic"] = {"0": 7, "10": 7, "20": 7, "30": 7, "40": 7, "50": 7, "60": 7}

    runCounter = 0
    runAgain = 6

    def __init__(self):
        return

    # Étape 1
    def _cloud_disabled(self):
        # Cloud coupé (Mode2=off) : la découverte des clims se fait quand même UNE
        # fois au démarrage (login + ListDevices), puis plus aucune requête cloud
        # (ni interrogation d'unités, ni énergie). Voir self.cloud_muted.
        # Le mode "local seul" (Mode2=local) est un cloud coupé, en plus strict.
        return str(Parameters.get('Mode2', '') or '').strip().lower() in ('off', 'local')

    def _language_code(self):
        # Langue MELCloud (Mode3) : vide ou invalide -> 0 (anglais) au lieu de planter
        try:
            return int(str(Parameters.get("Mode3", "") or "").strip())
        except ValueError:
            return 0

    def _local_only(self):
        # Mode2=local : aucune connexion cloud, jamais, même pas pour la
        # découverte. Les clims sont trouvées en cherchant leurs adaptateurs
        # WiFi sur le réseau (LocalLayer.hunt_step).
        return str(Parameters.get('Mode2', '') or '').strip().lower() == 'local'

    def _cache_units_complete(self):
        # Vrai si le cache a rechargé au moins une unité ET que TOUTES ont leur
        # MAC : le local peut alors tout piloter, la redécouverte cloud est
        # inutile. Sert à rester muet dès le démarrage quand Mode2=off.
        return bool(self.list_units) and all(u.get('macaddr') for u in self.list_units)

    def _cloud_refresh_seconds(self):
        # Intervalle d'interrogation cloud (Mode2). Robuste au champ vide/invalide :
        # certains Domoticz ne stockent pas la valeur du menu déroulant et le
        # renvoient vide -> int('') planterait. On retombe alors sur 300s, comme
        # le défaut du sélecteur (même logique défensive que Mode1). Quand le cloud
        # est coupé (Mode2=off), cette valeur n'est de toute façon plus utilisée
        # une fois la découverte faite (cloud_muted) : on renvoie le défaut sans
        # loguer d'avertissement « invalide ».
        raw = str(Parameters.get('Mode2', '') or '').strip()
        if raw.lower() in ('off', 'local'):
            return 300
        try:
            seconds = int(raw)
        except (TypeError, ValueError):
            seconds = 0
        if seconds <= 0:
            Domoticz.Log("Cloud : intervalle Mode2 '{}' invalide -> 300s par défaut.".format(raw))
            seconds = 300
        return seconds

    def onStart(self):
        Domoticz.Log("Plugin : MELCloud v{} — démarrage".format(PLUGIN_VERSION))
        self.internetWasDown = False
        # Observations d'énergie par MAC (cf. _flag_energy_measurement) :
        # rechargées depuis le cache juste après, survivent aux redécouvertes.
        self.energy_flags = {}
        # Décalage du compteur de groupe par SN : (règle, offset Wh), cf. _sync_energy_devices
        self.group_offsets = {}
        # Coefficients d'énergie par clim : {nom ou MAC: coefficient}
        self.energy_factors = {}
        # Correction de puissance par mode, cf. _power_correction
        self.power_settings = None
        self.power_stamp = None
        # ensure instance-local state
        self.list_units = []
        # Bâtiments vus à la découverte cloud (mode vacances), voir _holiday_*.
        self.buildings = []
        self.holiday_pending = None

        self.heartbeat_interval = 10  # secondes
        Domoticz.Heartbeat(self.heartbeat_interval)

        refresh_seconds = self._cloud_refresh_seconds()
        self.runCounter = max(1, int(refresh_seconds / self.heartbeat_interval))

        self.dict_devices = {}
        self.unit_info_last_ts = {}
        self.unit_info_min_interval = 2.0
        self.http_error_count = 0  # backoff sur erreurs HTTP (500/429...)
        # Rafraîchissement périodique de la consommation (ListDevices).
        self.energy_interval_beats = 180   # 180 heartbeats x 10s = 30 min
        self.energy_counter = 6            # 1er rafraîchissement ~1 min après le démarrage

        # Empêche que d'anciennes listes/états restent « bloqués ».
        self.melcloud_key = None
        self.melcloud_state = "Not Ready"

        # Cloud coupé (Mode2=off) : passe à True une fois la découverte initiale
        # faite -> plus aucune requête cloud (unités + énergie + reconnexion).
        self.cloud_muted = False
        # Mode "local seul" : recherche des adaptateurs en cours, et compte à
        # rebours avant un nouveau tour quand aucune clim n'a été trouvée.
        self.local_hunting = False
        self.hunt_wait_beats = 0

        try:
            Domoticz.Debugging(int(Parameters["Mode6"]))
        except Exception:
            Domoticz.Debugging(0)

        # Icônes : résolution par nom (existantes dans Domoticz ou pack embarqué).
        self._ensure_icons()

        # ---------------- Couche LOCALE (WiFi direct, cloud en secours) --------
        self._init_local_layer()
        # Cache persisté (unités + IP) : permet un démarrage 100% local même
        # sans internet/cloud (l'utilisateur peut avoir coupé sa box).
        self._load_config_cache()

        # Avertissement si AUCUNE source de rafraîchissement ne restera active :
        # pas de couche locale opérante (self.local is None : Mode1=off, module
        # absent OU pycryptodome manquant) ET cloud coupé (Mode2=off). Message
        # basé sur le RÉSULTAT plutôt que sur un paramètre précis, pour rester
        # juste quelle que soit la cause de l'absence de local.
        if self.local is None and self._cloud_disabled():
            Domoticz.Error("Plugin : aucune source de données active — local indisponible "
                           "(voir les logs 'Local:' ci-dessus) ET cloud coupé "
                           "(Mode2=off). Après la découverte initiale des clims, "
                           "plus AUCUNE donnée ne sera rafraîchie. Activez le local "
                           "(Mode1) ou le cloud (Mode2).")

        # ---------------- Cloud MELCloud (chemin historique) -------------------
        # Le check internet (Mode4) ne bloque QUE le cloud : le local n'en a
        # pas besoin. S'il n'y a pas d'internet, le heartbeat tentera plus tard.
        self.melcloud_conn = None
        if self._local_only():
            # Local seul : jamais de cloud. Les clims du cache sont reprises
            # telles quelles, puis le réseau est fouillé pour en trouver
            # d'autres (1re install, ou clim ajoutée depuis).
            self.cloud_muted = True
            if self.local is None:
                Domoticz.Error("Plugin : mode local seul (Mode2) demandé, mais la "
                               "couche locale est indisponible (voir les logs "
                               "'Local:' ci-dessus). Aucune clim ne sera pilotée.")
                return True
            if self.list_units:
                self.melcloud_create_units(sync_energy=False)
            self.local_hunting = True
            Domoticz.Log("Plugin : mode local seul, aucune connexion au cloud. "
                         "{} clim(s) en cache, recherche des autres sur le "
                         "réseau.".format(len(self.list_units)))
        elif self._cloud_disabled() and self._cache_units_complete():
            # Cloud coupé + cache déjà complet (toutes les unités ont leur MAC) :
            # inutile de rouvrir le cloud pour redécouvrir. On garantit les
            # devices depuis le cache (sans toucher aux compteurs kWh) et on
            # reste muet dès le démarrage. La découverte cloud ne servira donc
            # qu'à la 1re install (cache vide) ou après ajout d'une clim.
            self.cloud_muted = True
            self.melcloud_create_units(sync_energy=False)
            Domoticz.Log("Cloud : coupé (Mode2=off) — {} unité(s) déjà en cache "
                         "(MAC connues), découverte cloud ignorée. Cloud muet dès "
                         "le démarrage.".format(len(self.list_units)))
        elif not str(Parameters.get('Username', '') or '').strip():
            # Identifiants devenus facultatifs (mode local seul) : hors de ce
            # mode, les oublier empêche toute découverte.
            Domoticz.Error("Plugin : email MELCloud vide. Le renseigner, ou choisir "
                           "'Local only' dans l'intervalle cloud (Mode2).")
        elif self._internet_ok():
            # NB : même Mode2=off ouvre la connexion ici si le cache est vide
            # (1re install) -> découverte des unités, puis passage muet.
            self._start_connection()
        return True

    # --- Icônes embarquées ------------------------------------------------------
    # Résolution PAR NOM, jamais par ID : si les icônes existent déjà dans
    # Domoticz (upload manuel historique OU pack déjà chargé), on prend leurs
    # IDs tels quels ; sinon on charge les zips livrés <Base>.zip (un par icône).
    # Mapping niveau->nom de base d'icône.
    ICON_BASES = {
        "fan_pic": {"0": "ClimSilence", "10": "ClimFan1", "20": "ClimFan2",
                    "30": "ClimFan3", "40": "ClimFan4", "50": "ClimAuto"},
        "vaneH_pic": {"0": "ClimGaucheDroite1", "10": "ClimGaucheDroite2",
                      "20": "ClimGaucheDroite3", "30": "ClimGaucheDroite4",
                      "40": "ClimGaucheDroite5", "50": "ClimGaucheDroiteOscillation",
                      "60": "ClimGaucheDroiteAuto"},
        "vaneV_pic": {"0": "ClimHautBas1", "10": "ClimHautBas2", "20": "ClimHautBas3",
                      "30": "ClimHautBas4", "40": "ClimHautBas5",
                      "50": "ClimHautBasOscillation", "60": "ClimHautBasAuto"},
        "vaneVConsole_pic": {"0": "ClimVerticale1", "10": "ClimVerticale2",
                             "20": "ClimVerticale3", "30": "ClimVerticale4",
                             "40": "ClimVerticale4", "50": "ClimVerticaleOscillation",
                             "60": "ClimVerticaleAuto"},
    }

    def _ensure_icons(self):
        # Domoticz ne gère qu'UNE icône par zip de plugin (constaté : avec un
        # zip multi-icônes, seule la dernière ligne d'icons.txt est prise).
        # D'où 26 zips individuels <Base>.zip. Si la Base existe déjà en BDD
        # (icônes uploadées à la main), Domoticz la RELIE au plugin sans rien
        # créer -> pas de doublon, IDs existants conservés.
        try:
            needed = sorted({b for m in self.ICON_BASES.values() for b in m.values()})
            missing_zips = []
            for base in needed:
                if base in Images:
                    continue
                # Zips dans icons/ uniquement (validé en réel le 2026-07-11).
                zip_name = "icons/" + base + ".zip"
                if os.path.isfile(os.path.join(_PLUGIN_DIR, zip_name)):
                    Domoticz.Image(Filename=zip_name).Create()
                else:
                    missing_zips.append(zip_name)
            replaced = 0
            for map_name, bases in self.ICON_BASES.items():
                for level, base in bases.items():
                    if base in Images:
                        self.domoticz_levels[map_name][level] = Images[base].ID
                        replaced += 1
            total = sum(len(m) for m in self.ICON_BASES.values())
            Domoticz.Log("Icônes : {}/{} entrée(s) résolue(s) par nom ; zips manquants : {}".format(
                replaced, total, missing_zips or "aucun"))
            if replaced < total:
                Domoticz.Error("Icônes : résolution incomplète (Images : {}) — les niveaux "
                               "non résolus utilisent l'icône standard (7).".format(
                                   sorted(str(k) for k in Images)))
        except Exception as e:
            Domoticz.Error("Icônes : résolution impossible ({}) — icônes standard (7).".format(e))

    # --- Couche locale : initialisation & helpers ------------------------------
    LOCAL_REFRESH_ALLOWED = (5, 10, 20, 30, 60, 120, 300)

    def _init_local_layer(self):
        self.local = None
        self.local_refresh_seconds = 0
        self.localRunCounter = 1          # 1re interrogation locale au 1er heartbeat
        self.thermo_map = {}              # mac -> idx thermomètre Domoticz
        self._local_ips_saved = {}        # dernier cache d'IP persisté

        raw = str(Parameters.get('Mode1', '') or '').strip().lower()
        if raw == 'off':
            Domoticz.Log("Local : désactivé (Mode1=off), fonctionnement cloud uniquement.")
            return
        try:
            seconds = int(raw)
        except (TypeError, ValueError):
            seconds = -1
        if seconds not in self.LOCAL_REFRESH_ALLOWED:
            # Valeur héritée d'une ancienne config (ex-champ GMT Offset) ou vide :
            # on retombe sur 30s plutôt que de désactiver silencieusement.
            Domoticz.Log("Local : intervalle Mode1 '{}' invalide -> 30s par défaut.".format(raw))
            seconds = 30

        if melcloud_local is None:
            Domoticz.Error("Local : module melcloud_local introuvable ({}) — cloud uniquement.".format(
                globals().get('_MELCLOUD_LOCAL_IMPORT_ERROR', '?')))
            return
        if not melcloud_local.LOCAL_AVAILABLE:
            Domoticz.Error("Local : lib pymitsubishi inutilisable ({}) — installer "
                           "pycryptodome dans le python de Domoticz. Cloud uniquement.".format(
                               melcloud_local.LOCAL_IMPORT_ERROR))
            return

        self.local_refresh_seconds = seconds
        self.local = melcloud_local.LocalLayer(
            log=Domoticz.Log, debug=Domoticz.Debug, error=Domoticz.Error)
        # En Docker bridge, l'interface du conteneur (172.x) ne dit rien du vrai
        # LAN : on déduit le(s) sous-réseau(x) des IPs des autres matériels
        # Domoticz (pont Hue, etc.) via l'API locale.
        self.local.set_subnet_hints(self._lan_hints_from_domoticz())
        if self._local_only():
            # Local seul : pas de cloud, donc pas de secours à annoncer
            Domoticz.Log("Local : activé (interrogation locale toutes les {}s, local seul, sans cloud).".format(seconds))
        else:
            Domoticz.Log("Local : activé (interrogation locale toutes les {}s, cloud en secours toutes les {}s).".format(
                seconds, self._cloud_refresh_seconds()))

        # Mode5 : mapping "mac=idx,mac=idx" pour la température distante.
        raw_map = str(Parameters.get('Mode5', '') or '').strip()
        if raw_map:
            for part in raw_map.replace(';', ',').split(','):
                if '=' not in part:
                    continue
                mac, _, idx = part.partition('=')
                try:
                    self.thermo_map[melcloud_local.norm_mac(mac)] = int(idx.strip())
                except ValueError:
                    Domoticz.Error("Local : entrée Mode5 invalide ignorée : '{}'".format(part))
            if self.thermo_map:
                Domoticz.Log("Local : température distante configurée : {}".format(self.thermo_map))

    def _lan_hints_from_domoticz(self):
        # IPs privées des autres matériels Domoticz (gethardware) -> le vrai LAN,
        # même depuis un conteneur bridge. Même mécanisme API que Mode4.
        import re
        import requests
        ips = []
        try:
            r = requests.get('http://127.0.0.1:8080/json.htm?type=command&param=gethardware',
                             timeout=2)
            for hw in r.json().get('result', []):
                addr = str(hw.get('Address', '') or '')
                m = re.match(r'^(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})$', addr.strip())
                if m:
                    ips.append(m.group(1))
        except Exception as e:
            Domoticz.Debug("Local : indices LAN — gethardware illisible ({})".format(e))
        return ips

    def _internet_ok(self):
        # Device Domoticz optionnel (Mode4) témoin de la connexion internet.
        # Ne gate QUE le chemin cloud.
        if not Parameters.get('Mode4'):
            return True
        status = self.getDomoticzDeviceStatus(int(Parameters['Mode4']))
        if status == 'Off':
            if not self.internetWasDown:
                Domoticz.Error('Cloud : connexion Internet absente (device ID {} = Off), cloud suspendu (le local continue).'.format(Parameters['Mode4']))
                self.internetWasDown = True
            return False
        if self.internetWasDown:
            Domoticz.Error('Cloud : connexion Internet rétablie.')
            self.internetWasDown = False
        return True

    @staticmethod
    def _cache_encode(value):
        # Domoticz avant 2026.2 n'échappe pas les guillemets des chaînes rangées
        # dans Configuration : le JSON enregistré devient illisible. Le base64
        # n'en contient aucun.
        return base64.b64encode(json.dumps(value).encode('utf-8')).decode('ascii')

    @staticmethod
    def _cache_decode(cfg, key, default):
        # Lit une valeur du cache : base64 (v2.2.19 et suivantes) ou JSON brut
        # (versions précédentes). Absente ou illisible : valeur par défaut.
        raw = cfg.get(key)
        if not raw:
            return default
        try:
            if raw[0] not in '[{':
                raw = base64.b64decode(raw, validate=True).decode('utf-8')
            value = json.loads(raw)
        except Exception:
            return default
        return value if isinstance(value, type(default)) else default

    def _load_config_cache(self):
        # Recharge unités + IP depuis Domoticz.Configuration : démarrage possible
        # sans cloud. Le cloud (UNITS_INIT) rafraîchira/écrasera à son retour.
        try:
            # None quand Domoticz n'arrive pas à relire la configuration.
            cfg = Domoticz.Configuration() or {}
        except Exception:
            cfg = {}
        units = self._cache_decode(cfg, 'units_cache', [])
        self.energy_flags = self._cache_decode(cfg, 'energy_flags', {})
        if units and not self.list_units:
            self.list_units = units
            for u in self.list_units:
                u['next_comm'] = False
            # NB : « depuis le cache local » ne veut PAS dire que le cloud est
            # coupé — ce rechargement a lieu à CHAQUE démarrage (avant le cloud)
            # pour un démarrage immédiat, même hors ligne. Le cloud se connecte
            # juste après si internet est là et Mode2 != off.
            Domoticz.Log("Cache : {} unité(s) rechargée(s) depuis le cache local "
                         "(démarrage immédiat) : {}".format(
                             len(units), ", ".join(u.get('name', '?') for u in units)))
        if self.local:
            self.local.set_units([{"mac": u.get('macaddr'), "name": u.get('name')}
                                  for u in self.list_units if u.get('macaddr')])
            ips = self._cache_decode(cfg, 'local_ips', {})
            self._local_ips_saved = dict(ips)
            self.local.set_cached_ips(ips)

    def _persist_config_cache(self):
        # Persiste unités + IP découvertes (Domoticz.Configuration, stocké en BDD).
        try:
            keep = ('name', 'id', 'macaddr', 'sn', 'building_id', 'outdoor_sn', 'idoffset', 'model')
            units = [{k: u.get(k) for k in keep} for u in self.list_units]
            # energy_flags : indexé par MAC, DÉLIBÉRÉMENT hors de units_cache.
            # La découverte cloud (UNITS_INIT) repart d'une list_units vide, ces
            # observations lentes y seraient perdues — cf.
            # _flag_energy_measurement.
            payload = {'units_cache': self._cache_encode(units),
                       'energy_flags': self._cache_encode(self.energy_flags)}
            if self.local:
                payload['local_ips'] = self._cache_encode(self.local.get_ips())
            # Écrit sans relire avant : une configuration abîmée se relit None et
            # bloquerait la réparation. Le plugin n'y range que ces clés.
            Domoticz.Configuration(payload)
        except Exception as e:
            Domoticz.Debug("Cache : persistance impossible ({})".format(e))

    def onStop(self):
        # Sécurité : ne jamais laisser des télécommandes physiquement bloquées
        # pendant que Domoticz est éteint (le sélecteur garde l'intention, le
        # verrou sera ré-appliqué au prochain démarrage).
        try:
            self._release_locks_on_stop()
        except Exception as e:
            Domoticz.Error("Local : levée des verrous à l'arrêt impossible : {}".format(e))
        Domoticz.Log("Plugin : arrêt.")

    # Étape 3
    def onConnect(self, Connection, Status, Description):
        if Status == 0:
            # Idempotence : lors d'une course de reconnexion, plusieurs objets
            # Connection peuvent se connecter ("connexion OK" en double). Une
            # seule doit piloter le login, sinon deux flux de requêtes partagent
            # le même melcloud_state -> désync ("Find 21 buildings"), TypeError
            # ligne 332 et SIGABRT du thread plugin. On n'accepte un onConnect
            # que si on n'est pas déjà connecté/en cours de login.
            if self.melcloud_state not in ("Not Ready", "LOGIN_FAILED"):
                Domoticz.Log("Cloud : connexion supplémentaire ignorée (état {})".format(self.melcloud_state))
                return
            Domoticz.Log("Cloud : connexion OK")
            self.melcloud_state = "READY"
            self.melcloud_login()
        else:
            Domoticz.Log("Cloud : échec de connexion : "+Description)

    @staticmethod
    def _utc_to_local(ts_utc):
        # Convertit un timestamp MelCloud (UTC, ex '2026-07-05T22:20:54.005')
        # en heure locale du système. astimezone() sans argument applique le
        # fuseau local, DST (été/hiver) inclus. En cas de format inattendu on
        # renvoie la chaîne telle quelle plutôt que de lever une exception.
        try:
            s = ts_utc.split(".")[0]  # on ignore les millisecondes
            dt = datetime.strptime(s, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            return dt.astimezone().strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return str(ts_utc)

    # Étape 13
    # Étape 14
    # Étape 16
    # Étape 17
    def extractDeviceData(self, device):
        dev = device.get("Device", {})
        name = device.get("DeviceName", "?")
        did = device.get("DeviceID", "?")

        has_meter = dev.get("HasEnergyConsumedMeter", False)
        raw = dev.get("CurrentEnergyConsumed", None)

        Domoticz.Debug("Cloud : EnergyCheck {} (DeviceID {}) HasEnergyConsumedMeter={} RawCurrentEnergyConsumed={}".format(
            name, did, has_meter, raw
        ))

        if not has_meter or raw is None:
            return 0.0

        try:
            return float(raw) / 1000.0
        except Exception:
            return 0.0

    # Étape 10
    # Étape 11
    def searchUnits(self, building, scope, idoffset):
        nr_of_Units = 0
        cEnergyConsumed = 0
        # Recherche dans le périmètre

        def oneUnit(self, device, idoffset, nr_of_Units, cEnergyConsumed, building, scope):
            self.melcloud_add_unit(device, idoffset)
            dev = device.get("Device", {})
            Domoticz.Debug("Cloud : DeviceLinkCheck {} (DeviceID {}) : keys={}".format(
                device.get("DeviceName","?"),
                device.get("DeviceID","?"),
                sorted(list(dev.keys()))
            ))
            idoffset += len(self.list_switchs)
            nr_of_Units += 1
            currentEnergyConsumed = self.extractDeviceData(device)
            cEnergyConsumed += currentEnergyConsumed
            Domoticz.Log("Cloud : trouvé {} dans le bâtiment {} \"{}\" | Consommation : {:.3f} kWh".format(
                device.get("DeviceName", "?"),
                building.get("Name", "?"),
                scope,
                currentEnergyConsumed
            ))
            return (nr_of_Units, idoffset, cEnergyConsumed)

        for item in building["Structure"][scope]:
            if scope == u'Devices':
                if item["Type"] == 0:
                    (nr_of_Units, idoffset, cEnergyConsumed) = oneUnit(self, item, idoffset,
                                                                       nr_of_Units, cEnergyConsumed,
                                                                       building, scope)
            elif scope in (u'Areas', u'Floors'):
                for device in item["Devices"]:
                    (nr_of_Units, idoffset, cEnergyConsumed) = oneUnit(self, device, idoffset,
                                                                       nr_of_Units, cEnergyConsumed,
                                                                       building, scope)
                if scope == u'Floors':
                    for device in item["Areas"]:
                        (nr_of_Units, idoffset, cEnergyConsumed) = oneUnit(self, device, idoffset,
                                                                   nr_of_Units, cEnergyConsumed,
                                                                   building, scope)

        text2log = u'Cloud : trouvé {} climatisation(s) (Type 0) dans le bâtiment {} "{}", consommation cumulée {:.0f} kWh'
        text2log = text2log.format(str(nr_of_Units), building["Name"], scope, cEnergyConsumed)
        Domoticz.Log(text2log)

        return (nr_of_Units, idoffset, cEnergyConsumed)

    # Étape 6
    # Étape 9
    def onMessage(self, Connection, Data):
        Status = int(Data["Status"])
        if Status == 200:
            self.http_error_count = 0  # réponse OK -> on remet le backoff à zéro
            strData = Data["Data"].decode("utf-8", "ignore")
            response = json.loads(strData)
            Domoticz.Debug("Cloud : réponse JSON : "+str(response))
            if self.melcloud_state == "LOGIN":
                if ("ErrorId" not in response.keys()) or (response["ErrorId"] is None):
                    Domoticz.Log("Cloud : connexion réussie")
                    self.melcloud_key = response["LoginData"]["ContextKey"]
                    self.melcloud_units_init()
                elif response["ErrorId"] == 1:
                    Domoticz.Log("Cloud : échec de connexion : vérifiez l'email et le mot de passe")
                    self.melcloud_state = "LOGIN_FAILED"
                else:
                    Domoticz.Log("Cloud : échec, erreur inconnue "+str(response["ErrorId"]))
                    self.melcloud_state = "LOGIN_FAILED"

            elif self.melcloud_state == "UNITS_INIT":
                # Garde anti-crash : en cas de course entre connexions, une
                # réponse de login (dict) peut arriver alors que l'état est
                # UNITS_INIT. Sans ce garde, "for building in response" itère
                # les clés du dict et building["Structure"] lève TypeError
                # -> exception non gérée ayant provoqué des SIGABRT.
                if not isinstance(response, list):
                    Domoticz.Error("Cloud : réponse UNITS_INIT inattendue (type {}), ignorée.".format(type(response).__name__))
                    return
                # Repartir d'une liste propre : évite les doublons d'unités
                # (clim traitée 2x) si un re-login survient.
                self.list_units = []
                try:
                    self._holiday_read_buildings(response, create=True)
                except Exception as e:
                    Domoticz.Error("Cloud : lecture du mode vacances impossible ({})".format(e))
                idoffset = 0
                Domoticz.Log("Cloud : trouvé " + str(len(response)) + " bâtiment(s)")
                for building in response:
                    Domoticz.Log("Cloud : trouvé " + str(len(building["Structure"]["Areas"])) +
                                 " zone(s) dans le bâtiment "+building["Name"])
                    Domoticz.Log("Cloud : trouvé " + str(len(building["Structure"]["Floors"])) +
                                 " étage(s) dans le bâtiment "+building["Name"])
                    # Recherche dans les devices
                    (nr_of_Units, idoffset, cEnergyConsumed) = self.searchUnits(building, "Devices", idoffset)
                    # Recherche dans les zones
                    (nr_of_Units, idoffset, cEnergyConsumed) = self.searchUnits(building, "Areas", idoffset)
                    # Recherche dans les étages
                    (nr_of_Units, idoffset, cEnergyConsumed) = self.searchUnits(building, "Floors", idoffset)
                self.melcloud_create_units()
                # Cloud coupé (Mode2=off) : la découverte est faite (liste + MAC),
                # on coupe TOUT le cloud (unités, énergie, reconnexion). Tout le
                # reste passe désormais par le local + le cache.
                if self._cloud_disabled():
                    self.cloud_muted = True
                    Domoticz.Log("Cloud : coupé (Mode2=off) — découverte terminée "
                                 "({} unité(s)). Plus aucune requête cloud (ni énergie).".format(
                                     len(self.list_units)))
                    if self.melcloud_conn is not None and (
                            self.melcloud_conn.Connecting() or self.melcloud_conn.Connected()):
                        self.melcloud_conn.Disconnect()
                    self.melcloud_conn = None
                    self.melcloud_state = "Not Ready"
                    self.melcloud_key = None
            elif self.melcloud_state == "UNIT_INFO":
                # Garde anti-crash : ne traiter que le petit dict attendu.
                if not isinstance(response, dict) or 'DeviceID' not in response:
                    Domoticz.Error("Cloud : réponse UNIT_INFO inattendue, ignorée.")
                    return
                for unit in self.list_units:
                    if unit['id'] == response['DeviceID']:
                        # Priorité LOCAL : si l'unité est servie en local, une
                        # réponse cloud (tardive ou périmée) ne doit pas écraser
                        # les données temps réel.
                        if self._unit_local_healthy(unit):
                            Domoticz.Debug("Cloud : UNIT_INFO ignoré pour {} (local sain)".format(unit['name']))
                            break
                        # Temp ambiante = capteur fiable (non surveillé par
                        # dzVents) -> toujours rafraîchie, même si le reste est
                        # rejeté, pour ne pas figer l'affichage.
                        unit['room_temp'] = response['RoomTemperature']
                        # Température extérieure : présente selon les modèles,
                        # d'où le .get(). Le local reste prioritaire.
                        # Même règle que côté local : le cloud recopie la
                        # valeur d'absence de l'unité (voir _outdoor_temp_usable).
                        if self._outdoor_temp_usable(response.get('Power'),
                                                     response.get('OperationMode'),
                                                     response.get('OutdoorTemperature')):
                            unit['outdoor_temp'] = float(response['OutdoorTemperature'])
                        # VALIDATION DE TRAME (remplace la garde Offline, qui
                        # était un mauvais signal - vraie ~90% du temps même quand
                        # tout va bien). Une clim réelle a TOUJOURS un mode valide
                        # (1 Chauf,2 Sec,3 Froid,7 Ventil,8 Auto) ET une consigne
                        # > 0. Les trames "zéro-tées" (OperationMode=0 et/ou
                        # SetTemperature<=0) sont des snapshots dégradés renvoyés
                        # hors-ligne : ce sont eux qui amorçaient le flapping.
                        # On les rejette (physiquement impossibles).
                        op_mode = response['OperationMode']
                        set_temp = response['SetTemperature']
                        if op_mode not in (1, 2, 3, 7, 8) or set_temp is None or set_temp <= 0:
                            Domoticz.Debug("Cloud : trame rejetée {0} : OperationMode={1} SetTemperature={2}".format(
                                unit['name'], op_mode, set_temp))
                            self._update_room_temp(unit)
                            break
                        # Trame valide -> on l'accepte entièrement.
                        Domoticz.Log("Cloud : mise à jour des infos de l'unité {0}.".format(unit['name']))
                        unit['power'] = response['Power']
                        unit['op_mode'] = op_mode
                        unit['set_temp'] = set_temp
                        unit['set_fan'] = response['SetFanSpeed']
                        unit['vaneH'] = response['VaneHorizontal']
                        unit['vaneV'] = self._clamp_vaneV(unit, response['VaneVertical'])
                        unit['next_comm'] = False
                        Domoticz.Debug("Cloud : infos unité (heartbeat) : "+str(unit))
                        self.domoticz_sync_switchs(unit)
                        break
            elif self.melcloud_state == "SET":
                if not isinstance(response, dict) or 'DeviceID' not in response:
                    Domoticz.Error("Cloud : réponse SET inattendue, ignorée.")
                    return
                for unit in self.list_units:
                    if unit['id'] == response['DeviceID']:
                        # NextCommunication est en UTC. On convertit vers l'heure
                        # locale du système, ce qui gère l'heure été/hiver (DST)
                        # automatiquement : plus besoin du paramètre GMT Offset.
                        next_comm = self._utc_to_local(response['NextCommunication'])
                        # next_comm est affiché sur le device « Infos unité » :
                        # texte utilisateur -> il suit la langue du plugin (comme
                        # tr()), contrairement au log ci-dessous qui reste FR fixe.
                        unit['next_comm'] = ("Prochaine synchro à " if _is_french()
                                             else "Next sync at ") + next_comm
                        Domoticz.Log("Cloud : prochaine synchro programmée : " + next_comm)
                        self.domoticz_sync_switchs(unit)
            elif self.melcloud_state == "ENERGY_REFRESH":
                # Rafraîchissement périodique de la consommation (l'énergie n'est
                # que dans ListDevices). On met à jour energy_wh par clim SANS
                # reconstruire list_units, puis on synchronise les compteurs kWh.
                if not isinstance(response, list):
                    Domoticz.Error("Cloud : réponse ENERGY_REFRESH inattendue, ignorée.")
                    return
                for dev in self._iter_ata_devices(response):
                    did = dev.get("DeviceID")
                    for unit in self.list_units:
                        if unit['id'] == did:
                            d = dev.get("Device", {})
                            # Source de SECOURS : si le local sert cette clim, on
                            # ignore le relevé cloud (plus vieux, autre origine).
                            # L'alimenter aussi ferait reculer le compteur.
                            if d.get("HasEnergyConsumedMeter") and not self._unit_local_healthy(unit):
                                self._energy_feed(unit, d.get("CurrentEnergyConsumed") or 0, 'cloud')
                            break
                self._sync_energy_devices()
                # Même réponse : on y relit l'état du mode vacances.
                try:
                    self._holiday_read_buildings(response, create=False)
                except Exception as e:
                    Domoticz.Error("Cloud : lecture du mode vacances impossible ({})".format(e))
            elif self.melcloud_state == "HOLIDAY":
                self._holiday_answer(response)
            else:
                Domoticz.Log("Cloud : état non implémenté : " + self.melcloud_state)
        else:
            try:
                body = Data.get("Data", b"")
                if isinstance(body, (bytes, bytearray)):
                    body = body.decode("utf-8", "ignore")
                Domoticz.Error("Cloud : erreur HTTP {} dans l'état {}. Corps de la réponse : {}".format(
                    Data.get("Status"), self.melcloud_state, str(body)[:200]
                ))
            except Exception as e:
                Domoticz.Error("Cloud : code d'erreur reçu {} (échec de décodage du corps : {})".format(Data.get("Status"), e))
            # Backoff : sur erreurs HTTP répétées (500/429...), on espace les
            # requêtes pour ne pas marteler l'API MelCloud. On repousse la
            # prochaine interrogation de +60s par erreur consécutive, plafonné à 10 min.
            if self.melcloud_state == "HOLIDAY":
                self._holiday_answer(None)
            self.http_error_count = getattr(self, 'http_error_count', 0) + 1
            backoff_beats = min(self.http_error_count * 6, 60)  # 6 heartbeats = 60s ; cap 600s
            self.runCounter = max(self.runCounter, backoff_beats)
            Domoticz.Debug("Cloud : backoff : {} erreur(s) consécutive(s) -> prochaine interrogation dans {} heartbeats".format(
                self.http_error_count, backoff_beats))

    def onCommand(self, Unit, Command, Level, Hue):
        Domoticz.Log("Action : commande reçue — unité " + str(Unit) +
                     " : paramètre '" + str(Command) + "', niveau " + str(Level))
        # Sélecteurs "verrou télécommande" (Unit >= 200) : fonction locale
        # uniquement (le cloud MELCloud ne l'expose pas).
        if Unit >= self.LOCK_UNIT_BASE:
            return self._command_remote_lock(Unit, Level)
        # Interrupteurs "Mode vacances" (Unit 190+) : fonction cloud seule.
        if Unit >= self.HOLIDAY_UNIT_BASE:
            return self._command_holiday(Unit, Command)
        # Les compteurs kWh (Unit >= 100) ne sont pas des interrupteurs : la
        # logique switch ci-dessous planterait (unité introuvable). On ignore.
        if Unit >= self.ENERGY_UNIT_INDOOR_BASE:
            return True
        # ~ Récupère la fonction du sélecteur : mode, ventilation, consigne...
        switch_id = Unit
        while switch_id > 7:
            switch_id -= 7
        switch_type = self.list_switchs[switch_id-1]["name"]
        # ~ Récupère l'unité dans le tableau des unités
        current_unit = False
        for unit in self.list_units:
            if (unit['idoffset'] + self.list_switchs[switch_id-1]["id"]) == Unit:
                current_unit = unit
                break
        if switch_type == 'Mode':
            if Level == 0:
                flag = 1
                current_unit['power'] = False
                Domoticz.Log("Action : extinction de l'unité "+current_unit['name'] +
                             " (ID " + str(current_unit['idoffset']) + ")")
                Devices[1+current_unit['idoffset']].Update(nValue=0, sValue=str(Level), Image=9)
                Devices[2+current_unit['idoffset']].Update(nValue=0,
                                                           sValue=str(Devices[Unit + 1].sValue))
                Devices[3+current_unit['idoffset']].Update(nValue=0,
                                                           sValue=str(Devices[Unit + 2].sValue))
                Devices[4+current_unit['idoffset']].Update(nValue=0,
                                                           sValue=str(Devices[Unit + 3].sValue))
                Devices[5+current_unit['idoffset']].Update(nValue=0,
                                                           sValue=str(Devices[Unit + 4].sValue))
                Devices[6+current_unit['idoffset']].Update(nValue=0,
                                                           sValue=str(Devices[Unit + 5].sValue))
            elif Level == 10:
                Domoticz.Log("Action : passage en CHAUD de l'unité "+current_unit['name'])
                Devices[1+current_unit['idoffset']].Update(nValue=1, sValue=str(Level), Image=15)
            elif Level == 20:
                Domoticz.Log("Action : passage en FROID de l'unité "+current_unit['name'])
                Devices[1+current_unit['idoffset']].Update(nValue=1, sValue=str(Level), Image=16)
            elif Level == 30:
                Domoticz.Log("Action : passage en VENTILATION de l'unité "+current_unit['name'])
                Devices[1+current_unit['idoffset']].Update(nValue=1, sValue=str(Level), Image=7)
            elif Level == 40:
                Domoticz.Log("Action : passage en DÉSHUMIDIFICATION de l'unité "+current_unit['name'])
                Devices[1+current_unit['idoffset']].Update(nValue=1, sValue=str(Level), Image=11)
            elif Level == 50:
                Domoticz.Log("Action : passage en AUTO de l'unité "+current_unit['name'])
                Devices[1+current_unit['idoffset']].Update(nValue=1, sValue=str(Level), Image=9)
            if Level != 0:
                current_unit['power'] = True
                current_unit['op_mode'] = self.domoticz_levels['mode'][str(Level)]
                flag = 3  # Power (1) + OperationMode (2)
                Devices[2+current_unit['idoffset']].Update(nValue=1,
                                                           sValue=str(Devices[Unit + 1].sValue))
                Devices[3+current_unit['idoffset']].Update(nValue=1,
                                                           sValue=str(Devices[Unit + 2].sValue))
                Devices[4+current_unit['idoffset']].Update(nValue=1,
                                                           sValue=str(Devices[Unit + 3].sValue))
                Devices[5+current_unit['idoffset']].Update(nValue=1,
                                                           sValue=str(Devices[Unit + 4].sValue))
                Devices[6+current_unit['idoffset']].Update(nValue=1,
                                                           sValue=str(Devices[Unit + 5].sValue))
        elif switch_type == 'Fan':
            flag = 8
            current_unit['set_fan'] = self.domoticz_levels['fan'][str(Level)]
            image = self.domoticz_levels['fan_pic'].get(str(Level), 7)
            Domoticz.Log("Action : changement de VENTILATION à {0} pour {1} ".format(self.domoticz_levels['fan'][str(Level)], current_unit['name']))
            Devices[Unit].Update(nValue=Devices[Unit].nValue, sValue=str(Level), Image=image)
        elif switch_type == 'Temp':
            flag = 4
            consigne = self._clamp_set_temp(Level, current_unit.get('op_mode'))
            if consigne != float(Level):
                # Hors plage, la clim ignore la commande entière : on borne
                # et on aligne tout de suite le device sur la valeur envoyée.
                Domoticz.Log("Action : consigne {0} hors plage pour {1}, écrêtée à {2}".format(
                    Level, unit['name'], consigne))
            else:
                Domoticz.Log("Action : changement de consigne à " + str(Level) + " pour "+unit['name'])
            current_unit['set_temp'] = str(consigne)
            Devices[Unit].Update(nValue=Devices[Unit].nValue, sValue=str(consigne))
        elif switch_type == 'Vane Horizontal':
            flag = 256
            current_unit['vaneH'] = self.domoticz_levels['vaneH'][str(Level)]
            image = self.domoticz_levels['vaneH_pic'].get(str(Level), 7)
            Domoticz.Debug("Action : changement de vanne horizontale à {0} pour {1}".format(self.domoticz_levels['vaneH'][str(Level)], current_unit['name']))
            Devices[Unit].Update(nValue=Devices[Unit].nValue, sValue=str(Level), Image=image)
        elif switch_type == 'Vane Vertical':
            flag = 16
            demande = self._vaneV_levels(current_unit).get(str(Level), self.VANEV_AUTO)
            vaneV = self._clamp_vaneV(current_unit, demande)
            if vaneV != demande:
                # Position 5 demandée sur une console (device hérité à 7 niveaux) :
                # on retombe sur la 4 et on aligne le sélecteur tout de suite,
                # sinon la synchro suivante le ferait sauter tout seul.
                Level = 30
                Domoticz.Log("Action : {} est une console (4 positions), vanne verticale ramenée de 5 à 4.".format(current_unit['name']))
            current_unit['vaneV'] = vaneV
            image = self._vaneV_icon_id(current_unit, Level)
            Domoticz.Debug("Action : changement de vanne verticale à {0} pour {1}".format(vaneV, current_unit['name']))
            Devices[Unit].Update(nValue=Devices[Unit].nValue, sValue=str(Level), Image=image)
        else:
            Domoticz.Log("Action : device introuvable")
        # ---- Envoi : LOCAL d'abord (immédiat), cloud MELCloud en secours ------
        # La ligne d'envoi porte la SOURCE réellement utilisée (Local:/Cloud:) :
        # _send_command_local logue « Local : … » s'il prend la main, sinon on
        # bascule ici sur le cloud et on le trace explicitement.
        if not self._send_command_local(current_unit, flag):
            Domoticz.Log("Cloud : commande envoyée à {} (confirmation à la prochaine synchro)".format(
                current_unit.get('name') if current_unit else '?'))
            self.melcloud_set_json(current_unit, flag)
        return True

    def _defer_local_poll(self):
        # Repousse la prochaine interrogation locale, à appeler après une
        # commande locale acceptée.
        #
        # POURQUOI : le compte à rebours de l'interrogation locale tourne seul,
        # sans se soucier des commandes. Une commande envoyée juste avant son
        # échéance était donc relue quelques secondes plus tard, alors que
        # l'adaptateur n'avait pas encore appliqué le changement : le plugin
        # relisait l'ANCIEN état et l'écrivait par-dessus le device, faisant
        # revenir le sélecteur en arrière dans l'interface. Le temps d'un ou
        # deux cycles de plus, l'unité suivait et l'affichage se calait. Le
        # symptôme est aléatoire par nature (0 à un intervalle complet), et
        # d'autant plus visible que l'adaptateur est lent à confirmer.
        #
        # Repartir d'un cycle complet donne à la clim le temps de s'exécuter,
        # au lieu d'un reliquat de cycle qui peut être nul. Pas de plancher :
        # l'intervalle choisi reste respecté, y compris court (5s), où le
        # symptôme ne s'observe pas avec des adaptateurs rapides.
        self.localRunCounter = max(1, int(self.local_refresh_seconds / self.heartbeat_interval))

    def _send_command_local(self, unit, flag):
        # Traduit le couple (unit, EffectiveFlags MELCloud) en commande locale.
        # Renvoie True si la commande est partie en local (pas de SET cloud),
        # False pour laisser le chemin cloud prendre le relais.
        if not unit or not self._unit_local_healthy(unit):
            return False
        kwargs = {}
        if flag & 1:
            kwargs['power'] = bool(unit.get('power', False))
        if (flag & 2) and unit.get('op_mode') not in ("", None):
            kwargs['op_mode'] = int(unit['op_mode'])
        if (flag & 4) and unit.get('set_temp') not in ("", None):
            kwargs['set_temp'] = float(unit['set_temp'])
        if (flag & 8) and unit.get('set_fan') not in ("", None):
            kwargs['set_fan'] = int(unit['set_fan'])
        if (flag & 16) and unit.get('vaneV') not in ("", None):
            kwargs['vaneV'] = int(unit['vaneV'])
        if (flag & 256) and unit.get('vaneH') not in ("", None):
            kwargs['vaneH'] = int(unit['vaneH'])
        if not kwargs:
            return False
        try:
            ok = self.local.command(unit['macaddr'], **kwargs)
        except Exception as e:
            Domoticz.Error("Local : commande {} en échec ({}) -> bascule cloud".format(
                unit.get('name'), e))
            return False
        if ok:
            Domoticz.Log("Local : commande envoyée à {} {} (confirmation à la prochaine interrogation)".format(
                unit.get('name'), kwargs))
            self._defer_local_poll()
            # Trace dans le device texte "Unit Infos" (équivalent du NextCommunication cloud).
            u_txt = self.list_switchs[6]["id"] + unit["idoffset"]
            if u_txt in Devices:
                # Texte affiché à l'utilisateur -> il suit la langue du plugin
                # (Mode3), comme « Prochaine synchro à » côté cloud. Le log
                # juste au-dessus, lui, reste en français fixe.
                Devices[u_txt].Update(nValue=1, sValue=("Commande locale à " if _is_french()
                                                       else "Local command at ") +
                                      datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            return True
        Domoticz.Log("Local : indisponible pour {} -> bascule cloud".format(unit.get('name')))
        return False

    # --- Verrou télécommande (local uniquement) --------------------------------
    LOCK_UNIT_BASE = 200
    LOCK_LEVEL_TO_FLAGS = {0: 0, 10: 1, 20: 2, 30: 4, 40: 7}  # Unlocked|Power|Mode|Temp|Tout

    def _ensure_lock_devices(self):
        # Sélecteurs de verrou télécommande, créés uniquement si la couche
        # locale est active (fonction inaccessible via le cloud).
        if self.local is None:
            return
        block = len(self.list_switchs)
        for unit in self.list_units:
            idx = unit['idoffset'] // block
            u_lock = self.LOCK_UNIT_BASE + idx
            if u_lock not in Devices:
                Domoticz.Log("Plugin : device verrou créé : {} - Verrou télécommande (Unit {})".format(
                    unit['name'], u_lock))
                options = {"LevelNames": tr_levels("Unlocked|Power|Mode|Temperature|All"),
                           "LevelOffHidden": "false", "SelectorStyle": "0"}
                Domoticz.Device(Name=unit['name'] + " - " + tr("Remote lock"), Unit=u_lock,
                                TypeName="Selector Switch", Image=9, Options=options,
                                Used=0).Create()

    def _lock_flags_for_unit(self, unit):
        # Flags de verrou voulus d'après le SÉLECTEUR Domoticz de l'unité
        # (source de vérité de l'intention utilisateur). 0 si device absent.
        block = len(self.list_switchs)
        u_lock = self.LOCK_UNIT_BASE + (unit['idoffset'] // block)
        if u_lock not in Devices:
            return 0
        try:
            level = int(float(Devices[u_lock].sValue or 0))
        except (TypeError, ValueError):
            return 0
        return self.LOCK_LEVEL_TO_FLAGS.get(level, 0)

    def _restore_lock_if_wanted(self, unit):
        # Au (re)démarrage : si le sélecteur dit « verrouillé », on ré-applique
        # physiquement le verrou dès que la clim répond en local. Une fois par
        # session ; le device Domoticz n'est pas modifié.
        if unit.get('_lock_restored'):
            return
        unit['_lock_restored'] = True
        flags = self._lock_flags_for_unit(unit)
        if flags:
            try:
                if self.local.set_remote_lock(unit['macaddr'], flags):
                    Domoticz.Log("Local : verrou télécommande {} ré-appliqué au démarrage (flags {}).".format(
                        unit['name'], flags))
                else:
                    unit['_lock_restored'] = False  # clim pas prête -> réessai à la prochaine interrogation
            except Exception as e:
                Domoticz.Error("Local : verrou télécommande {} — ré-application impossible ({})".format(
                    unit.get('name'), e))

    def _release_locks_on_stop(self):
        # À l'ARRÊT du plugin : déverrouiller physiquement les télécommandes
        # (sans toucher aux devices Domoticz) pour ne pas laisser l'utilisateur
        # bloqué si Domoticz reste éteint. Le démarrage suivant re-verrouille
        # selon l'état des sélecteurs (_restore_lock_if_wanted).
        if self.local is None:
            return
        for unit in self.list_units:
            if not unit.get('macaddr'):
                continue
            if self._lock_flags_for_unit(unit):
                try:
                    if self.local.set_remote_lock(unit['macaddr'], 0):
                        Domoticz.Log("Local : verrou télécommande {} levé (arrêt du plugin) — "
                                     "sera ré-appliqué au prochain démarrage.".format(unit['name']))
                except Exception as e:
                    Domoticz.Error("Local : verrou télécommande {} — levée impossible à l'arrêt ({})".format(
                        unit.get('name'), e))

    def _command_remote_lock(self, Unit, Level):
        flags = self.LOCK_LEVEL_TO_FLAGS.get(int(Level))
        if flags is None or self.local is None:
            return True
        block = len(self.list_switchs)
        for unit in self.list_units:
            if self.LOCK_UNIT_BASE + (unit['idoffset'] // block) == Unit:
                ok = False
                try:
                    ok = self.local.set_remote_lock(unit['macaddr'], flags)
                except Exception as e:
                    Domoticz.Error("Local : verrou télécommande {} en échec : {}".format(
                        unit.get('name'), e))
                if ok:
                    Domoticz.Log("Local : verrou télécommande {} -> flags {}".format(unit['name'], flags))
                    Devices[Unit].Update(nValue=(1 if flags else 0), sValue=str(Level))
                else:
                    Domoticz.Error("Local : verrou télécommande {} — clim injoignable en local.".format(
                        unit.get('name')))
                break
        return True

    # --- Mode vacances MELCloud (cloud seul) ----------------------------------
    # Un interrupteur par bâtiment, plage 190+ (voir le découpage des Unit plus
    # bas, à côté de TEMP_UNIT_OUTDOOR_BASE). API relevée dans l'appli web
    # MELCloud et testée le 2026-12-03 : POST HolidayMode/Update, dates en
    # heure locale, date de fin obligatoire.
    HOLIDAY_UNIT_BASE = 190
    HOLIDAY_DURATION_DAYS = 365

    def _holiday_read_buildings(self, response, create):
        # Relit la liste des bâtiments et leur état HMEnabled dans une réponse
        # ListDevices. create=True (découverte) : crée les interrupteurs absents.
        if not isinstance(response, list):
            return
        buildings = []
        for i, building in enumerate(response):
            if not isinstance(building, dict):
                continue
            ids = [d.get("DeviceID") for d in self._iter_ata_devices([building])
                   if d.get("DeviceID") is not None]
            buildings.append({"id": building.get("ID"), "name": building.get("Name") or "MELCloud",
                              "tz": building.get("TimeZone"), "device_ids": ids,
                              "enabled": bool(building.get("HMEnabled")),
                              "unit": self.HOLIDAY_UNIT_BASE + i})
        if not buildings:
            return
        self.buildings = buildings
        for b in buildings:
            u = b["unit"]
            if u >= self.LOCK_UNIT_BASE:
                Domoticz.Error("Cloud : trop de bâtiments, mode vacances ignoré pour {}".format(b["name"]))
                continue
            if u not in Devices:
                if not create:
                    continue
                Domoticz.Device(Name=b["name"] + " - " + tr("Holiday mode"), Unit=u,
                                TypeName="Switch", Image=9, Used=1).Create()
                # Création refusée ("Accepter les nouveaux dispositifs" coupé
                # dans Domoticz) : on passe, sans bloquer la découverte.
                if u not in Devices:
                    continue
                Domoticz.Log("Plugin : device mode vacances créé : {} (Unit {})".format(b["name"], u))
            # Une commande en attente de réponse fait foi sur l'ancien état lu.
            if self.holiday_pending and self.holiday_pending[0] == u:
                continue
            n = 1 if b["enabled"] else 0
            self._update_if_changed(Devices[u], n, "On" if n else "Off")

    def _holiday_body(self, b, enabled):
        now = datetime.now()
        try:
            end = now.replace(year=now.year + 1)
        except ValueError:  # 29 février
            end = now.replace(year=now.year + 1, day=28)
        def d(t):
            return {"Year": t.year, "Month": t.month, "Day": t.day,
                    "Hour": t.hour, "Minute": t.minute, "Second": 0}
        # Cible = le BÂTIMENT (et non la liste de ses clims) : testé le
        # 2026-12-21, c'est la seule façon pour que HMEnabled du bâtiment dans
        # ListDevices suive (activé par Devices, il restait à False).
        tz = {"Buildings": [b["id"]], "Floors": [], "Areas": [], "Devices": []}
        if b.get("tz") is not None:
            tz["TimeZone"] = b["tz"]
        return {"Enabled": bool(enabled), "StartDate": d(now), "EndDate": d(end),
                "HMTimeZones": [tz], "SkipPage1": True}

    def _command_holiday(self, Unit, Command):
        b = next((x for x in self.buildings if x["unit"] == Unit), None)
        enabled = str(Command).strip().lower() == "on"
        refus = None
        if self.cloud_muted:
            refus = ("le mode vacances passe par le cloud MELCloud, coupé ici (Mode2=off)")
        elif b is None or not b["device_ids"]:
            refus = "bâtiment inconnu (découverte cloud pas encore faite)"
        # NB : melcloud_state peut rester "UNITS_INIT" longtemps (clims servies
        # en local, plus aucune requête cloud) : seuls comptent la clé de
        # session et une connexion vivante.
        elif (self.melcloud_key is None or self.melcloud_state in ("LOGIN_FAILED", "LOGIN")
              or self.melcloud_conn is None
              or not (self.melcloud_conn.Connecting() or self.melcloud_conn.Connected())):
            refus = "cloud MELCloud pas prêt, réessayer dans un moment"
        if refus:
            Domoticz.Error("Cloud : mode vacances refusé : " + refus + ".")
            if Unit in Devices:
                prev = 1 if (b and b["enabled"]) else 0
                Devices[Unit].Update(nValue=prev, sValue="On" if prev else "Off")
            return True
        body = self._holiday_body(b, enabled)
        Domoticz.Log("Cloud : mode vacances {} pour le bâtiment {}{}".format(
            "ACTIVÉ" if enabled else "COUPÉ", b["name"],
            " (fin {:04d}-{:02d}-{:02d})".format(body["EndDate"]["Year"], body["EndDate"]["Month"],
                                                  body["EndDate"]["Day"]) if enabled else ""))
        Devices[Unit].Update(nValue=1 if enabled else 0, sValue="On" if enabled else "Off")
        self.holiday_pending = (Unit, enabled)
        self.melcloud_send_data_json(self.melcloud_urls["holiday_set"],
                                     json.dumps(body, separators=(",", ":")), "HOLIDAY")
        return True

    def _holiday_answer(self, response):
        # Réponse à HolidayMode/Update (None = erreur HTTP). Succès : l'état
        # mémorisé suit. Échec : l'interrupteur revient à l'état d'avant.
        # Réponse d'une autre requête (UNIT_INFO/SET) arrivée entre-temps : on
        # attend encore la nôtre.
        if isinstance(response, dict) and "DeviceID" in response:
            return
        pending, self.holiday_pending = self.holiday_pending, None
        if not pending:
            return
        Unit, enabled = pending
        b = next((x for x in self.buildings if x["unit"] == Unit), None)
        if isinstance(response, dict) and response.get("Success"):
            if b:
                b["enabled"] = enabled
            Domoticz.Log("Cloud : mode vacances confirmé par MELCloud ({}).".format("actif" if enabled else "coupé"))
            return
        Domoticz.Error("Cloud : mode vacances refusé par MELCloud : {}".format(str(response)[:200]))
        if Unit in Devices:
            prev = 1 if (b and b["enabled"]) else 0
            Devices[Unit].Update(nValue=prev, sValue="On" if prev else "Off")

    def onNotification(self, Name, Subject, Text, Status, Priority, Sound, ImageFile):
        # Callback standard Domoticz : non exploité par ce plugin (aucune logique
        # sur les notifications). Conservé pour la complétude de l'interface,
        # tracé en Debug seulement.
        Domoticz.Debug("Plugin : notification reçue : {},{},{}".format(Name, Subject, Text))

    def onDisconnect(self, Connection):
        Domoticz.Log("Cloud : déconnecté")
        self.melcloud_state = "Not Ready"
        self.melcloud_key = None
        self.melcloud_conn = None   # IMPORTANT : rejeter l'objet Connection
        self.runAgain = 1           # reconnexion rapide

    # Étape 2
    # Étape 21
    def getDomoticzDeviceStatus(self, idx):
        import requests
        try:
            url = 'http://127.0.0.1:8080/json.htm?type=command&param=getdevices&rid={}'.format(idx)
            r = requests.get(url, timeout=2)
            data = r.json()
            if 'result' in data and len(data['result']) > 0:
                return data['result'][0]['Status']  # Devrait être 'On' ou 'Off'
        except Exception as e:
            Domoticz.Error('Cloud : erreur en lisant le statut Internet via device {} : {}'.format(idx, str(e)))
        return 'Off'

    def getDomoticzDeviceTemp(self, idx):
        # Température d'un device Domoticz (thermomètre) via l'API JSON locale —
        # même mécanisme éprouvé que getDomoticzDeviceStatus. None si illisible.
        import requests
        try:
            url = 'http://127.0.0.1:8080/json.htm?type=command&param=getdevices&rid={}'.format(idx)
            r = requests.get(url, timeout=2)
            data = r.json()
            if 'result' in data and len(data['result']) > 0:
                temp = data['result'][0].get('Temp')
                if temp is not None:
                    return float(temp)
        except Exception as e:
            Domoticz.Debug('Local : thermomètre idx {} illisible : {}'.format(idx, str(e)))
        return None

    # --- Couche locale : heartbeat -------------------------------------------
    def _unit_local_healthy(self, unit):
        return (self.local is not None and unit.get('macaddr')
                and self.local.is_healthy(unit['macaddr']))

    @staticmethod
    def _is_console(unit):
        # Console au sol Mitsubishi = famille de modèles MFZ* (ex. MFZ-KT25VG).
        # Le modèle vient de MELCloud (Units[].Model, persisté dans le cache).
        # Repli héritage : l'install historique nommait la console "Clim Chambre".
        model = str(unit.get('model') or '').strip().upper()
        if model:
            return model.startswith('MFZ')
        return unit.get('name') == "Clim Chambre"

    # --- Vanne verticale : sélecteur à géométrie variable -----------------------
    # Les consoles au sol (MFZ*) n'ont que 4 positions, les autres modèles 5,
    # alors que MELCloud expose le même sélecteur 1..5 à tout le monde. Les
    # devices créés à partir de la v2.2.5 pour une console n'ont donc que
    # 6 entrées (1|2|3|4|Swing|Auto) au lieu de 7. Comme Domoticz ne permet pas
    # de retirer un niveau d'un device existant, les deux géométries coexistent :
    # on lit les LevelNames du device RÉEL et on en déduit le mapping, plutôt
    # que de supposer laquelle est en place.
    VANEV_SWING = 7
    VANEV_AUTO = 0

    @classmethod
    def _vaneV_device_unit(cls, unit):
        return cls.list_switchs[4]["id"] + unit["idoffset"]

    @classmethod
    def _vaneV_level_names(cls, unit):
        # Renvoie la liste des libellés du sélecteur, ou None si illisible.
        # Selon les versions de Domoticz, LevelNames arrive en clair ou en base64.
        try:
            options = Devices[cls._vaneV_device_unit(unit)].Options or {}
        except Exception:
            return None
        raw = options.get("LevelNames", "")
        if not raw:
            return None
        if "|" not in raw:
            try:
                raw = base64.b64decode(raw).decode("utf-8")
            except Exception:
                return None
        return raw.split("|")

    @classmethod
    def _vaneV_positions(cls, unit):
        # Nombre de positions NUMÉROTÉES du sélecteur en place (hors Swing/Auto).
        names = cls._vaneV_level_names(unit)
        if names is not None and len(names) == 6:
            return 4
        return 5

    @classmethod
    def _vaneV_levels(cls, unit):
        # level Domoticz -> valeur MELCloud, calqué sur le device en place.
        positions = cls._vaneV_positions(unit)
        levels = {str(i * 10): i + 1 for i in range(positions)}
        levels[str(positions * 10)] = cls.VANEV_SWING
        levels[str((positions + 1) * 10)] = cls.VANEV_AUTO
        return levels

    @classmethod
    def _vaneV_icon_base(cls, unit, level):
        console = cls._is_console(unit)
        family = "ClimVerticale" if console else "ClimHautBas"
        positions = cls._vaneV_positions(unit)
        try:
            rank = int(level) // 10
        except (TypeError, ValueError):
            return None
        if rank < positions:
            # Console restée sur un device 7 niveaux : pas d'icône « 5 », on
            # réutilise celle de la 4e position (la vanne y est de toute façon).
            return family + str(min(rank + 1, 4 if console else 5))
        if rank == positions:
            return family + "Oscillation"
        if rank == positions + 1:
            return family + "Auto"
        return None

    def _vaneV_icon_id(self, unit, level):
        # 7 = icône standard Domoticz, repli si le pack n'a pas pu être chargé.
        base = self._vaneV_icon_base(unit, level)
        try:
            if base and base in Images:
                return Images[base].ID
        except Exception:
            pass
        return 7

    @classmethod
    def _clamp_vaneV(cls, unit, vane):
        # Position 5 sur une console : elle n'existe pas physiquement, on la
        # rabat sur la 4. Ne concerne que les devices hérités (7 niveaux) —
        # ceux créés avec 6 entrées ne peuvent plus la demander.
        try:
            if int(vane) == 5 and cls._is_console(unit):
                return 4
        except (TypeError, ValueError):
            pass
        return vane

    # Bornes de consigne par mode (1 = Chauffage, 2 = Sec, 3 = Froid, 8 = Auto).
    # Seul le plafond chauffage (31) est mesuré (MFZ-KT25VG) ; le reste suit les
    # valeurs usuelles Mitsubishi. Ventilation (7) : pas de consigne, pas de borne.
    SET_TEMP_BOUNDS = {1: (10.0, 31.0), 2: (16.0, 31.0), 3: (16.0, 31.0), 8: (16.0, 31.0)}

    @classmethod
    def _clamp_set_temp(cls, temp, op_mode):
        # Une consigne hors plage n'est pas écrêtée par la clim : elle est
        # ignorée, avec tout le changeset. On la borne donc avant l'envoi.
        temp = float(temp)
        try:
            bounds = cls.SET_TEMP_BOUNDS.get(int(op_mode))
        except (TypeError, ValueError):
            bounds = None
        if not bounds:
            return temp
        return min(max(temp, bounds[0]), bounds[1])

    @staticmethod
    def _round_remote_temp(temp, op_mode):
        # La clim encode la température par pas de 0,5° (les dixièmes sont
        # perdus). Arrondi conservateur selon le mode : en FROID/SEC on prend
        # le pas SUPÉRIEUR (surestimer la chaleur -> elle ne s'arrête pas trop
        # tôt), en CHAUD le pas INFÉRIEUR. Auto/Ventil : au plus proche.
        # Un multiple de 0,5 exact reste inchangé (28,0 -> 28,0).
        half_steps = round(float(temp) * 2, 6)  # tue la poussière flottante
        if op_mode in (2, 3):        # 2 = Sec, 3 = Froid
            return math.ceil(half_steps) / 2.0
        if op_mode == 1:             # 1 = Chauffage
            return math.floor(half_steps) / 2.0
        return round(half_steps) / 2.0

    def _local_heartbeat(self):
        if self.local is None:
            return
        if self._local_only():
            self._local_hunt_beat()
        if not self.list_units:
            return
        # Découverte progressive tant qu'il manque des IP (1 étape par beat,
        # bornée en durée pour ne pas bloquer le thread du plugin).
        try:
            self.local.discovery_step()
        except Exception as e:
            Domoticz.Error("Local : discovery_step a échoué : {}".format(e))

        self.localRunCounter -= 1
        if self.localRunCounter > 0:
            return
        self.localRunCounter = max(1, int(self.local_refresh_seconds / self.heartbeat_interval))

        for unit in self.list_units:
            mac = unit.get('macaddr')
            if not mac:
                continue
            state = None
            try:
                state = self.local.poll(mac)
            except Exception as e:
                Domoticz.Error("Local : interrogation de {} a échoué : {}".format(unit.get('name'), e))
            if not state:
                # Local muet : le cloud prendra le relais pour l'ÉTAT, mais il
                # ne fournit AUCUNE puissance instantanée (voir
                # _sync_energy_devices). Sans remise à zéro, le compteur
                # garderait le dernier W lu indéfiniment, sans aucun signal :
                # une clim débranchée continuerait d'afficher 900 W. On attend
                # que l'unité soit déclarée non saine (seuil d'échecs de
                # melcloud_local) pour ne pas clignoter sur un raté isolé.
                # L'ÉNERGIE cumulée, elle, n'est pas touchée : elle reste
                # valable, c'est un total.
                if unit.get('power_w') and not self._unit_local_healthy(unit):
                    Domoticz.Log("Local : {} injoignable — puissance instantanée remise "
                                 "à 0 (le cloud ne la fournit pas ; l'énergie cumulée "
                                 "est conservée)".format(unit.get('name')))
                    unit['power_w'] = 0
                    self._sync_energy_devices()
                continue  # local down -> le chemin cloud prendra le relais
            self._local_sync_unit(unit, state)
            # Re-verrouillage télécommande si le sélecteur le demande (une fois
            # par session, dès que la clim répond — cf. levée à l'arrêt).
            self._restore_lock_if_wanted(unit)
            # Température distante : ré-injectée à chaque interrogation locale (la clim
            # repasse sinon sur son capteur interne après un délai).
            idx = self.thermo_map.get(melcloud_local.norm_mac(mac))
            if idx:
                temp = self.getDomoticzDeviceTemp(idx)
                if temp is not None:
                    # Arrondi au pas de 0,5° selon le mode (sup. en froid/sec,
                    # inf. en chaud) : la clim ignore les dixièmes.
                    temp_inj = self._round_remote_temp(temp, unit.get('op_mode'))
                    if self.local.inject_room_temp(mac, temp_inj):
                        Domoticz.Debug("Local : {} régule sur {}°C (mesuré {}°C, thermo idx {})".format(
                            unit.get('name'), temp_inj, temp, idx))

        # Persistance du cache d'IP quand il change (découverte/révocation).
        current_ips = self.local.get_ips()
        if current_ips != self._local_ips_saved:
            self._local_ips_saved = dict(current_ips)
            self._persist_config_cache()

    # Mode "local seul" : attente entre deux tours de recherche quand aucune
    # clim n'a été trouvée (360 heartbeats x 10 s = 1 h).
    HUNT_RETRY_BEATS = 360

    def _local_hunt_beat(self):
        # Une tranche de la recherche d'adaptateurs inconnus par heartbeat.
        # Un tour complet au démarrage ; si rien n'est trouvé du tout, nouveau
        # tour toutes les heures. Une clim ajoutée plus tard est trouvée au
        # prochain redémarrage du plugin.
        if not self.local_hunting:
            if self.list_units or self.hunt_wait_beats <= 0:
                return
            self.hunt_wait_beats -= 1
            if self.hunt_wait_beats > 0:
                return
            self.local_hunting = True
        try:
            done, found = self.local.hunt_step()
        except Exception as e:
            Domoticz.Error("Local : recherche des clims en échec : {}".format(e))
            done, found = True, []
        for mac, ip in found:
            self._add_local_unit(mac, ip)
        if done:
            self.local_hunting = False
            if self.list_units:
                Domoticz.Log("Local : recherche terminée, {} clim(s) : {}".format(
                    len(self.list_units),
                    ", ".join(u.get('name', '?') for u in self.list_units)))
            else:
                self.hunt_wait_beats = self.HUNT_RETRY_BEATS
                Domoticz.Error("Local : aucune clim trouvée sur le réseau. Vérifier que "
                               "les adaptateurs WiFi sont sur le même réseau que "
                               "Domoticz. Nouvel essai dans une heure.")

    def _add_local_unit(self, mac, ip):
        # Déclare une clim trouvée sur le réseau, sans le cloud. On passe par
        # melcloud_add_unit avec une fiche minimale, pour que l'unité ait
        # exactement les mêmes champs qu'une unité venue du cloud.
        # Sans cloud : pas de nom (nom par défaut d'après la fin de la MAC, à
        # renommer dans Domoticz), pas de DeviceID ni de bâtiment (donc ni
        # secours cloud ni mode vacances), pas de modèle.
        block = len(self.list_switchs)
        idoffset = max([u['idoffset'] for u in self.list_units] + [-block]) + block
        name = "Clim " + mac.replace(':', '')[-4:]
        self.melcloud_add_unit({"DeviceName": name, "DeviceID": None,
                                "MacAddress": mac,
                                "SerialNumber": self.local.serials.get(mac),
                                "BuildingID": None, "Device": {}}, idoffset)
        # Groupe extérieur inconnu en local : un groupe par clim. Sans ça, toutes
        # les clims tomberaient dans le même groupe "?" et leurs compteurs
        # seraient additionnés à tort.
        self.list_units[-1]['outdoor_sn'] = "LOCAL-" + mac
        self.list_units[-1].pop('energy_seed', None)
        self.local.set_units([{"mac": mac, "name": name}])
        self.local.set_cached_ips({mac: ip})
        Domoticz.Log("Local : nouvelle clim {} trouvée en {} (MAC {})".format(name, ip, mac))
        self.melcloud_create_units(sync_energy=False)

    def _local_sync_unit(self, unit, state):
        # Recopie l'état local (déjà en valeurs MELCloud-style) dans le dict de
        # l'unité puis synchronise les devices Domoticz. Données temps réel et
        # fiables -> PAS de debounce (contrairement au chemin cloud).
        unit['power'] = state['power']
        unit['op_mode'] = state['op_mode']
        unit['set_temp'] = state['set_temp']
        unit['set_fan'] = state['set_fan']
        unit['vaneH'] = state['vaneH']
        unit['vaneV'] = self._clamp_vaneV(unit, state['vaneV'])
        if state.get('room_temp') is not None:
            unit['room_temp'] = state['room_temp']
        # Température extérieure : uniquement compresseur en marche (voir
        # _outdoor_temp_usable). Sinon on garde la dernière valeur connue,
        # Domoticz n'ayant pas d'état « inconnu » pour une température.
        if self._outdoor_temp_usable(state.get('power'), state.get('op_mode'),
                                     state.get('outdoor_temp')):
            unit['outdoor_temp'] = float(state['outdoor_temp'])
        unit['next_comm'] = False
        unit['_src'] = 'local'
        Domoticz.Debug("Local : interrogation {} : {}".format(unit.get('name'), state))
        try:
            self.domoticz_sync_switchs(unit)
        finally:
            unit['_src'] = None
        # Énergie/puissance locales -> compteurs kWh (Wh cumulés + W instantanés).
        # Le local est prioritaire : tant qu'il répond, il est la source du
        # compteur et le cloud n'y touche pas (voir _energy_feed).
        if state.get('energy_wh') is not None:
            self._energy_feed(unit, state['energy_wh'], 'local')
        unit['power_w'] = state.get('power_w') or 0
        self._flag_energy_measurement(unit, state)
        self._sync_energy_devices()

    def _flag_energy_measurement(self, unit, state):
        # OBSERVATION SEULE — ne change rien à l'affichage (voir les notes de
        # version). But : savoir quelles unités mesurent réellement leur
        # consommation, avant d'en tirer des conséquences dans une version
        # ultérieure.
        #
        # Constaté sur un multi-split : la mesure du groupe extérieur est portée
        # ENTIÈREMENT par une seule unité intérieure (le port A). Les autres
        # déclarent 0 W même en marche, et leur compteur n'avance que par le pas
        # d'arrondi de 100 Wh — une consommation fictive, qui entre en plus dans
        # le total du groupe (une somme). Sur d'autres installations, chaque
        # unité mesure : aucune règle en dur ne convient, il faut observer.
        #
        # Deux marqueurs, persistés avec le cache de configuration :
        #   measures       : l'unité a déjà déclaré une puissance non nulle. Une
        #                    seule observation suffit. L'absence n'est PAS une
        #                    preuve inverse tant que l'unité n'a pas tourné, d'où
        #                    l'absence de décision automatique à ce stade.
        #   carries_group  : l'unité déclare une puissance alors qu'elle est à
        #                    l'ARRÊT. C'est la signature de l'unité porteuse : ce
        #                    qu'elle mesure est la consommation du groupe entier,
        #                    pas la sienne.
        watts = int(state.get('power_w') or 0)
        if watts <= 0:
            return
        mac = melcloud_local.norm_mac(unit.get('macaddr') or '')
        if not mac:
            return
        flags = self.energy_flags.setdefault(mac, {})
        dirty = False
        if not flags.get('measures'):
            flags['measures'] = True
            dirty = True
            Domoticz.Log("Énergie : {} mesure sa consommation (première puissance "
                         "non nulle observée : {} W)".format(unit.get('name'), watts))
        if not state.get('power') and not flags.get('carries_group'):
            flags['carries_group'] = True
            dirty = True
            Domoticz.Log("Énergie : {} déclare {} W alors qu'elle est à l'arrêt — elle "
                         "porte la mesure de tout son groupe extérieur, pas la "
                         "sienne".format(unit.get('name'), watts))
        if dirty:
            self._persist_config_cache()

    # Étape 20
    def onHeartbeat(self):
        # ---------------- LOCAL (prioritaire, indépendant d'internet) ----------
        self._local_heartbeat()

        # ---------------- CLOUD (secours) ---------------------------------------
        # Cloud coupé (Mode2=off) ET découverte déjà faite : plus rien côté cloud
        # (aucune interrogation d'unité, aucun rafraîchissement d'énergie, aucune
        # reconnexion). Tant que la découverte n'a pas abouti, cloud_muted reste
        # False -> la connexion/découverte initiale continue d'être tentée.
        if self.cloud_muted:
            return

        if not self._internet_ok():
            return

        # Unit info
        self.runCounter = self.runCounter - 1
        if (self.runCounter <= 0):
            Domoticz.Debug("Cloud : interrogation de l'unité")
            refresh_seconds = self._cloud_refresh_seconds()
            self.runCounter = max(1, int(refresh_seconds / self.heartbeat_interval))
            if (self.melcloud_conn is not None and (self.melcloud_conn.Connecting() or self.melcloud_conn.Connected())):
               if self.melcloud_state != "LOGIN_FAILED":
                   Domoticz.Debug("Cloud : ID de clé courant : "+str(self.melcloud_key))
                   for unit in self.list_units:
                       # Une unité servie par le local n'est PAS pollée au cloud
                       # (données cloud périmées vs temps réel local).
                       if self._unit_local_healthy(unit):
                           continue
                       self.melcloud_get_unit_info(unit)
        else:
            Domoticz.Debug("Cloud : interrogation de l'unité dans " + str(self.runCounter) + " heartbeats.")
            # Rafraîchissement de la consommation UNIQUEMENT sur un beat sans
            # interrogation d'unités : évite que la réponse ListDevices se télescope
            # avec les réponses UNIT_INFO (elles partagent melcloud_state).
            self.energy_counter -= 1
            if self.energy_counter <= 0:
                self.energy_counter = self.energy_interval_beats
                # L'énergie est fournie en temps réel par le local : le refresh
                # cloud (ListDevices) ne sert que si une unité n'a pas de local sain.
                need_cloud_energy = any(not self._unit_local_healthy(u) for u in self.list_units)
                if (need_cloud_energy and self.list_units and self.melcloud_key is not None
                        and self.melcloud_conn is not None
                        and (self.melcloud_conn.Connecting() or self.melcloud_conn.Connected())
                        and self.melcloud_state not in ("LOGIN_FAILED", "UNITS_INIT", "Not Ready")):
                    Domoticz.Debug("Cloud : rafraîchissement de l'énergie (ListDevices)")
                    self.melcloud_send_data(self.melcloud_urls["list_unit"], None, "ENERGY_REFRESH")
        # Connection
        if (self.melcloud_conn is None or self.melcloud_state == "LOGIN_FAILED" or self.melcloud_state == "Not Ready"):
            self.runAgain = self.runAgain - 1
            if self.runAgain <= 0:
                # _start_connection refuse d'ouvrir une connexion parallèle si
                # une est déjà vivante -> plus de "connexion OK" en double.
                # list_units est purgé côté UNITS_INIT, inutile de le faire ici.
                self._start_connection()
                self.runAgain = 6
                self.runCounter = 0
            else:
                Domoticz.Debug("Cloud : https en échec. Reconnexion dans "+str(self.runAgain)+" heartbeats.")

    # Étape 19
    def _ensure_unit_devices(self, unit):
        # (Re)crée les devices interrupteurs MANQUANTS d'une unité (Mode, Fan,
        # Temp, vannes, Room Temp, Unit Infos). Idempotent : ne touche pas à ceux
        # qui existent. Appelé à la création ET avant chaque sync, pour survivre
        # à une suppression manuelle de device côté Domoticz (sinon KeyError).
        for switch in self.list_switchs:
            u = switch["id"] + unit["idoffset"]
            if u in Devices:
                continue
            name = unit['name'] + " - " + tr(switch["name"])
            levels = switch.get("levels")
            if switch["name"] == "Vane Vertical" and self._is_console(unit):
                # Console au sol : 4 positions physiques, pas 5 (voir _vaneV_levels).
                levels = "1|2|3|4|Swing|Auto"
            if switch["typename"] == "Selector Switch":
                opts = {"LevelNames": tr_levels(levels),
                        "LevelOffHidden": "false", "SelectorStyle": "1"}
                Domoticz.Device(Name=name, Unit=u, TypeName=switch["typename"],
                                Image=switch["image"], Options=opts, Used=1).Create()
            elif switch["typename"] == "Thermostat":
                Domoticz.Device(Name=name, Unit=u, Type=242, Subtype=1, Used=1).Create()
            else:
                Domoticz.Device(Name=name, Unit=u, TypeName=switch["typename"], Used=1).Create()
            Domoticz.Log("Plugin : device (re)créé : {} (Unit {})".format(name, u))

    # Libellés du sélecteur Mode d'avant le renommage (plugin d'origine). Sert
    # uniquement à reconnaître un device à migrer : on ne réécrit que ceux-là,
    # jamais un sélecteur qu'un utilisateur aurait personnalisé.
    _MODE_LEVELS_LEGACY = ("Off|Warm|Cold|Vent|Dry|Auto",
                           "Arrêt|Chauffage|Refroidissement|Ventilation|Séchage|Auto")

    def _migrate_mode_level_names(self):
        # « Warm » et « Cold » venaient du plugin d'origine et ne sont pas le
        # vocabulaire d'une climatisation. Les devices existants ne sont jamais
        # recréés (voir _ensure_unit_devices), donc sans cette migration le
        # renommage ne profiterait qu'aux nouvelles installations.
        #
        # Seuls les LIBELLÉS changent : les niveaux (0, 10, 20…) et leur ordre
        # sont identiques, donc aucun script existant ne casse — sauf s'il
        # compare le texte du niveau au lieu de sa valeur.
        wanted = tr_levels("Off|Heating|Cooling|Fan|Drying|Auto")
        for unit in self.list_units:
            u = self.list_switchs[0]["id"] + unit["idoffset"]
            if u not in Devices:
                continue
            try:
                raw = (Devices[u].Options or {}).get("LevelNames", "")
            except Exception:
                continue
            if raw and "|" not in raw:
                try:
                    raw = base64.b64decode(raw).decode("utf-8")
                except Exception:
                    continue
            if raw not in self._MODE_LEVELS_LEGACY or raw == wanted:
                continue
            dev = Devices[u]
            dev.Update(nValue=dev.nValue, sValue=str(dev.sValue),
                       Options={"LevelNames": wanted, "LevelOffHidden": "false",
                                "SelectorStyle": "1"})
            Domoticz.Log("Plugin : libellés du sélecteur Mode mis à jour pour {} "
                         "(les niveaux sont inchangés)".format(unit.get('name')))

    def melcloud_create_units(self, sync_energy=True):
        Domoticz.Log("Plugin : infos des unités : " + str(self.list_units))
        # Création idempotente, par unité : on (re)crée uniquement les devices
        # manquants. Avant, le bloc était gardé par len(Devices)==0 -> si
        # l'utilisateur supprimait les devices d'une clim (les autres restant),
        # ils n'étaient jamais recréés et le sync plantait (KeyError).
        for device in self.list_units:
            self._ensure_unit_devices(device)
        # Renommage des modes : les devices déjà en place ne repassent pas par
        # la création, il faut donc les mettre à jour explicitement.
        self._migrate_mode_level_names()
        # Compteurs kWh : création si absents (installs neuves ET existantes)
        # puis renseignement des valeurs déjà connues via ListDevices.
        self._ensure_energy_devices()
        # Graine cloud posée à la découverte : elle n'amorce le compteur que
        # pour les clims que le local ne sert pas. Pour les autres, le premier
        # heartbeat local fera l'amorçage avec la bonne source.
        for u in self.list_units:
            seed = u.pop('energy_seed', None)
            if seed and not self._unit_local_healthy(u):
                self._energy_feed(u, seed, 'cloud')
        # sync_energy=False sur le chemin « cache seul » (cloud coupé au démarrage) :
        # le cache ne stocke PAS l'énergie, donc synchroniser écrirait 0 Wh et
        # écraserait les compteurs cumulés en base. On laisse le LOCAL renseigner
        # les vraies valeurs (power_w/énergie) au premier heartbeat local.
        if sync_energy:
            self._sync_energy_devices()
        self._ensure_lock_devices()
        # Couche locale : (re)déclare les unités (MAC) et persiste le cache
        # unités+IP pour les démarrages sans cloud.
        if self.local:
            self.local.set_units([{"mac": u.get('macaddr'), "name": u.get('name')}
                                  for u in self.list_units if u.get('macaddr')])
            self.local.set_cached_ips(self._local_ips_saved)
        self._persist_config_cache()

    def _start_connection(self):
        # Point UNIQUE de création/ouverture de connexion MELCloud. Refuse d'en
        # ouvrir une seconde tant qu'une est vivante (Connecting/Connected) :
        # c'est la garde qui empêche les connexions parallèles à l'origine des
        # "connexion OK" en double, de la désync d'état et du SIGABRT.
        if self._local_only():
            # Local seul : aucune connexion, jamais (ni découverte, ni secours
            # d'une commande locale en échec).
            Domoticz.Debug("Cloud : mode local seul, connexion refusée")
            return False
        if self.melcloud_conn is not None and (self.melcloud_conn.Connecting() or self.melcloud_conn.Connected()):
            Domoticz.Debug("Cloud : connexion déjà vivante, pas de nouvelle ouverture")
            return False
        self.melcloud_key = None
        self.melcloud_state = "Not Ready"
        self.melcloud_conn = Domoticz.Connection(Name="MELCloud", Transport="TCP/IP",
                                                 Protocol="HTTPS", Address=self.melcloud_baseurl,
                                                 Port=self.melcloud_port)
        if __name__ == "__main__":
            self.melcloud_conn.bp = self
        self.melcloud_conn.Connect()
        return True

    def _ensure_connected(self):
        # Passe par le point unique _start_connection (garde anti-parallele).
        if self.melcloud_conn is None or not (self.melcloud_conn.Connecting() or self.melcloud_conn.Connected()):
            self._start_connection()
            return False  # pas encore connecté, on réessaiera
        return True  # connecté ou en cours de connexion

    # Étape 5
    # Étape 8
    def melcloud_send_data(self, url, values, state):
        if not self._ensure_connected():
            Domoticz.Debug("Cloud : pas encore connecté -> envoi ignoré (nouvelle tentative plus tard)")
            return True
        self.melcloud_state = state
        if self.melcloud_key is not None:
            headers = {'Content-Type': 'application/x-www-form-urlencoded;',
                       'Host': self.melcloud_baseurl,
                       'User-Agent': 'Domoticz/1.0',
                       'X-MitsContextKey': self.melcloud_key}
            if state == "SET":
                self.melcloud_conn.Send({'Verb': 'POST', 'URL': url, 'Headers': headers, 'Data': values})
            else:
                self.melcloud_conn.Send({'Verb': 'GET', 'URL': url, 'Headers': headers, 'Data': values})
        else:
            headers = {'Content-Type': 'application/x-www-form-urlencoded;',
                       'Host': self.melcloud_baseurl,
                       'User-Agent': 'Domoticz/1.0'}
            self.melcloud_conn.Send({'Verb': 'POST', 'URL': url, 'Headers': headers, 'Data': values})
        return True

    def melcloud_send_data_json(self, url, values, state):
        if not self._ensure_connected():
            Domoticz.Debug("Cloud : pas encore connecté -> envoi ignoré (nouvelle tentative plus tard)")
            return True
        # Empêche les requêtes UNIT_INFO qui se chevauchent -> réduit massivement les 500
        self.melcloud_state = state
        if self.melcloud_key is not None:
            headers = {'Content-Type': 'application/json;',
                       'Host': self.melcloud_baseurl,
                       'User-Agent': 'Domoticz/1.0',
                       'X-MitsContextKey': self.melcloud_key}
            if state in ("SET", "HOLIDAY"):
                self.melcloud_conn.Send({'Verb': 'POST', 'URL': url, 'Headers': headers, 'Data': values})
            else:
                self.melcloud_conn.Send({'Verb': 'GET', 'URL': url, 'Headers': headers, 'Data': values})
        else:
            headers = {'Content-Type': 'application/x-www-form-urlencoded;',
                       'Host': self.melcloud_baseurl,
                       'User-Agent': 'Domoticz/1.0'}
            self.melcloud_conn.Send({'Verb': 'POST', 'URL': url, 'Headers': headers, 'Data': values})
        return True

    # Étape 4
    def melcloud_login(self):
        data = "AppVersion=1.34.12.0&Persist=True&Email={0}&Password={1}&Language={2}".format(Parameters["Username"], Parameters["Password"], self._language_code())
        data = "AppVersion=1.31.0.0&Email={0}&Password={1}&Language={2}".format(Parameters["Username"], Parameters["Password"], self._language_code())
        self.melcloud_send_data(self.melcloud_urls["login"], data, "LOGIN")
        return True

    # Étape 12
    # Étape 15
    def melcloud_add_unit(self, device, idoffset):
        melcloud_unit = {}
        melcloud_unit['name'] = device["DeviceName"]
        melcloud_unit['id'] = device["DeviceID"]
        melcloud_unit['macaddr'] = device["MacAddress"]
        melcloud_unit['sn'] = device["SerialNumber"]
        melcloud_unit['building_id'] = device["BuildingID"]
        melcloud_unit['power'] = ""
        melcloud_unit['op_mode'] = ""
        melcloud_unit['room_temp'] = ""
        melcloud_unit['outdoor_temp'] = None
        melcloud_unit['set_temp'] = ""
        melcloud_unit['set_fan'] = ""
        melcloud_unit['vaneH'] = ""
        melcloud_unit['vaneV'] = ""
        melcloud_unit['next_comm'] = False
        melcloud_unit['idoffset'] = idoffset
        # Énergie (Wh) et SN du groupe extérieur, pour les compteurs kWh.
        # CurrentEnergyConsumed n'existe que dans ListDevices (pas dans Device/Get).
        # Le relevé cloud n'est ici qu'une GRAINE : les devices n'existent pas
        # encore et on ne sait pas si le local prendra la main. Il est consommé
        # par melcloud_create_units, une fois les compteurs créés.
        dev = device.get("Device", {})
        try:
            melcloud_unit['energy_seed'] = float(dev.get("CurrentEnergyConsumed") or 0) if dev.get("HasEnergyConsumedMeter") else 0.0
        except Exception:
            melcloud_unit['energy_seed'] = 0.0
        # État du compteur monotone (voir _energy_feed) : source active, dernier
        # brut lu de cette source, cumul exposé à Domoticz.
        melcloud_unit['energy_wh'] = 0.0
        melcloud_unit['energy_src'] = None
        melcloud_unit['energy_ref'] = None
        melcloud_unit['energy_total'] = None
        melcloud_unit['outdoor_sn'] = None
        melcloud_unit['model'] = None   # modèle unité intérieure (ex. MFZ-KT25VG)
        for u in dev.get("Units", []):
            if not u.get("IsIndoor", True):
                melcloud_unit['outdoor_sn'] = u.get("SerialNumber")
            elif not melcloud_unit['model']:
                melcloud_unit['model'] = u.get("Model")
        self.list_units.append(melcloud_unit)

    # Étape 7
    def melcloud_units_init(self):
        self.melcloud_send_data(self.melcloud_urls["list_unit"], None, "UNITS_INIT")
        return True

    # --- Compteurs de consommation (kWh) --------------------------------------
    # Plage d'Unit dédiée pour NE PAS décaler les blocs par clim existants
    # (1..99 = Mode/Fan/...). 100+ = kWh intérieur par clim, 150+ = kWh par
    # groupe extérieur (somme des clims partageant le même SN extérieur).
    ENERGY_UNIT_INDOOR_BASE = 100
    ENERGY_UNIT_OUTDOOR_BASE = 150
    # 170+ = température extérieure par groupe extérieur. Plage dédiée, comme
    # les compteurs : l'ajouter à list_switchs décalerait les Unit de TOUTES
    # les installations existantes (idoffset avance de len(list_switchs)).
    #
    # Le découpage des Unit, à respecter avant d'ajouter une plage :
    #   1..99   blocs par clim (list_switchs, idoffset)
    #   100+    compteur kWh intérieur, un par clim
    #   150+    compteur kWh du groupe extérieur, un par groupe
    #   170+    température extérieure, un par groupe   <- ici
    #   190+    mode vacances, un par bâtiment (HOLIDAY_UNIT_BASE)
    #   200+    verrou télécommande, un par clim (LOCK_UNIT_BASE)
    TEMP_UNIT_OUTDOOR_BASE = 170

    # Correction de puissance du groupe extérieur, en W, retranchée au total
    # publié (résultat planché à 0). 0 = aucune correction, comportement
    # d'origine. Les décimales sont acceptées (13.25 est une valeur valide).
    #
    # À QUOI ÇA SERT : sur plusieurs multi-splits, la somme des puissances
    # annoncées par les unités intérieures dépasse ce que mesure un vrai
    # compteur d'énergie sur l'alimentation du groupe, d'un écart qui semble
    # CONSTANT (observé ~13-14 W à l'arrêt comme en marche, compteur ABB MID).
    # Ce réglage permet de le compenser sans attendre.
    #
    # ANCIEN RÉGLAGE, gardé pour ceux qui l'utilisent déjà. Il ne sert que si
    # power_correction.json n'existe pas. Préférer ce fichier (python3
    # power_correction.py) : un réglage par mode, conservé aux mises à jour.
    #
    # PORTÉE : puissance instantanée du groupe extérieur uniquement. Le compteur
    # d'énergie (kWh) n'est PAS corrigé : il vient du cumul monotone construit
    # par _energy_feed à partir des relevés d'énergie, pas de cette puissance.
    OUTDOOR_POWER_OFFSET_W = 0

    def _iter_ata_devices(self, response):
        # Parcourt une réponse ListDevices et rend chaque clim (Type 0),
        # où qu'elle soit (Devices / Areas / Floors + Areas des Floors).
        if not isinstance(response, list):
            return
        for building in response:
            struct = building.get("Structure", {})
            for dev in struct.get("Devices", []):
                if dev.get("Type") == 0:
                    yield dev
            for area in struct.get("Areas", []):
                for dev in area.get("Devices", []):
                    if dev.get("Type") == 0:
                        yield dev
            for floor in struct.get("Floors", []):
                for dev in floor.get("Devices", []):
                    if dev.get("Type") == 0:
                        yield dev
                for area in floor.get("Areas", []):
                    for dev in area.get("Devices", []):
                        if dev.get("Type") == 0:
                            yield dev

    def _outdoor_order(self):
        # Liste ordonnée des SN de groupes extérieurs uniques (ordre d'apparition).
        order = []
        for unit in self.list_units:
            sn = unit.get('outdoor_sn') or "?"
            if sn not in order:
                order.append(sn)
        return order

    def _ensure_energy_devices(self):
        # Crée les devices manquants rattachés aux groupes : compteurs kWh
        # (intérieur + groupe extérieur) et température extérieure. Idempotent
        # (ne touche pas aux devices existants), installs neuves ET existantes.
        block = len(self.list_switchs)
        for unit in self.list_units:
            idx = unit['idoffset'] // block
            u_in = self.ENERGY_UNIT_INDOOR_BASE + idx
            if u_in not in Devices:
                Domoticz.Log("Plugin : device énergie (intérieur) créé : {} - Consommation (Unit {})".format(unit['name'], u_in))
                Domoticz.Device(Name=unit['name'] + " - " + tr("Consumption"), Unit=u_in,
                                TypeName="kWh", Used=1).Create()
        for j, sn in enumerate(self._outdoor_order()):
            u_out = self.ENERGY_UNIT_OUTDOOR_BASE + j
            # Groupe inconnu (clim trouvée en local, "LOCAL-<mac>") : le nom de
            # la clim parle plus qu'une MAC.
            if str(sn).startswith("LOCAL-"):
                sn = next((u['name'] for u in self.list_units
                           if u.get('outdoor_sn') == sn), sn)
            if u_out not in Devices:
                Domoticz.Log("Plugin : device énergie (extérieur) créé : Groupe ext. {} (Unit {})".format(sn, u_out))
                Domoticz.Device(Name=tr("Outdoor group") + " " + str(sn) + " - " + tr("Consumption"), Unit=u_out,
                                TypeName="kWh", Used=1).Create()
            u_temp = self.TEMP_UNIT_OUTDOOR_BASE + j
            if u_temp not in Devices:
                Domoticz.Log("Plugin : device température extérieure créé : Groupe ext. {} (Unit {})".format(sn, u_temp))
                Domoticz.Device(Name=tr("Outdoor group") + " " + str(sn) + " - " + tr("Outdoor temp"), Unit=u_temp,
                                TypeName="Temperature", Used=1).Create()

    def _energy_slot(self, unit):
        # Unit Domoticz du compteur kWh intérieur de cette clim.
        return self.ENERGY_UNIT_INDOOR_BASE + unit['idoffset'] // len(self.list_switchs)

    @staticmethod
    def _device_energy_wh(u):
        # Énergie (Wh) actuellement en base pour un compteur kWh : 2e champ de
        # sValue ("puissance;énergie"). None si le device n'existe pas / illisible.
        if u not in Devices:
            return None
        try:
            return float(str(Devices[u].sValue).split(';')[1])
        except Exception:
            return None

    def _energy_feed(self, unit, raw_wh, src):
        # Alimente le compteur d'une clim depuis UNE source ('local' ou 'cloud').
        #
        # Le local et le cloud exposent deux totalisateurs distincts : le cloud
        # est en retard (l'unité pousse ses données à MelCloud à son rythme) et
        # le local est arrondi à l'hectowatt-heure. Écrire les deux dans le même
        # device faisait reculer le compteur à chaque relevé cloud, ce qui casse
        # le total journalier calculé par Domoticz (onglet Compteurs à 0 alors
        # que l'onglet Devices affiche le bon total).
        #
        # Règle : on n'expose jamais un brut, seulement un cumul (energy_total)
        # auquel on ajoute les SEULES progressions de la source active. Un
        # changement de source ne fait que reposer une référence : aucun saut,
        # aucun trou. Le cumul est monotone par construction.
        try:
            raw = float(raw_wh)
        except (TypeError, ValueError):
            return
        if raw <= 0:
            # Pas de compteur sur cette unité (ou relevé absent) : ne rien
            # écrire plutôt qu'écraser un cumul existant avec 0.
            return
        prev_src = unit.get('energy_src')
        prev_ref = unit.get('energy_ref')
        unit['energy_wh'] = raw          # dernier brut, à titre informatif
        unit['energy_src'] = src
        unit['energy_ref'] = raw
        if unit.get('energy_total') is None:
            # Première alimentation : on reprend le cumul déjà en base pour ne
            # pas casser l'historique au redémarrage du plugin. Device tout
            # neuf (ou vide) -> on adopte le brut comme point de départ.
            base = self._device_energy_wh(self._energy_slot(unit))
            unit['energy_total'] = base if base else raw
            Domoticz.Debug("Énergie : {} initialisée à {:.0f} Wh (source {}, brut {:.0f})".format(
                unit.get('name'), unit['energy_total'], src, raw))
            return
        if src != prev_src or prev_ref is None:
            Domoticz.Log("Énergie : {} bascule sur la source {} (brut {:.0f} Wh) — "
                         "nouvelle référence, cumul inchangé ({:.0f} Wh)".format(
                             unit.get('name'), src, raw, unit['energy_total']))
            return
        delta = raw - prev_ref
        if delta > 0:
            # Coefficient par clim (1 sans réglage) : seules les progressions
            # sont multipliées, l'historique déjà en base ne bouge pas.
            self._power_correction()
            unit['energy_total'] += delta * power_correction.energy_factor(
                self.energy_factors, unit.get('name'), unit.get('macaddr'))

    @staticmethod
    def _mac_key(unit):
        # MAC normalisée, clé de energy_flags. Vide si la couche locale n'a pas
        # pu être chargée : aucun marqueur n'existe alors, on reste en somme.
        if melcloud_local is None:
            return ''
        return melcloud_local.norm_mac(unit.get('macaddr') or '')

    def _power_correction(self):
        # Réglages de power_correction.json : {mode: (décalage, facteur)}, ou
        # None sans fichier. Relu dès que le fichier change, sans redémarrage.
        # Fichier invalide : on garde les derniers réglages valides.
        try:
            st = os.stat(power_correction.CONFIG_FILE)
            stamp = (st.st_mtime_ns, st.st_size)
        except OSError:
            stamp = None
        if stamp == self.power_stamp:
            return self.power_settings
        self.power_stamp = stamp
        if stamp is None:
            self.power_settings = None
            self.energy_factors = {}
            Domoticz.Log("Énergie : power_correction.json supprimé, plus de correction")
            return None
        try:
            self.power_settings, self.energy_factors = power_correction.load(
                power_correction.CONFIG_FILE)
            Domoticz.Log("Énergie : correction de puissance chargée : {}".format(
                ", ".join("{} (décalage {:g} W, facteur {:g})".format(m, o, k)
                          for m, (o, k) in (self.power_settings or {}).items()) or "aucune"))
            for key, factor in self.energy_factors.items():
                if any(power_correction.matches(key, u.get('name'), u.get('macaddr'))
                       for u in self.list_units):
                    Domoticz.Log("Énergie : {}, nouveaux kWh multipliés par {:g}".format(key, factor))
                else:
                    Domoticz.Error("Énergie : aucune clim connue pour l'instant sous \"{}\", coefficient "
                                   "{:g} sans effet (vérifier power_correction.json)".format(key, factor))
        except (OSError, ValueError) as e:
            Domoticz.Error("Énergie : power_correction.json ignoré ({}). Le recréer avec "
                           "python3 power_correction.py".format(e))
        return self.power_settings

    def _group_carriers(self):
        # Groupes extérieurs dont la mesure est portée par une unité "porteuse"
        # (marqueur carries_group, cf. _flag_energy_measurement) : {sn: {macs}}.
        # Seules les unités porteuses, ou qui ont déjà mesuré par elles-mêmes,
        # comptent dans ce groupe. Un groupe sans porteuse n'apparaît pas : la
        # somme de toutes ses unités reste la règle (chaque unité mesure).
        carriers = {}
        for unit in self.list_units:
            mac = self._mac_key(unit)
            if mac and self.energy_flags.get(mac, {}).get('carries_group'):
                carriers.setdefault(unit.get('outdoor_sn') or "?", set()).add(mac)
        for unit in self.list_units:
            sn = unit.get('outdoor_sn') or "?"
            mac = self._mac_key(unit)
            if sn in carriers and mac and self.energy_flags.get(mac, {}).get('measures'):
                carriers[sn].add(mac)
        return carriers

    def _sync_energy_devices(self):
        # Met à jour les compteurs kWh : intérieur par clim + somme par groupe
        # extérieur. sValue "puissance;énergie" (W;Wh). La puissance instantanée
        # vient du LOCAL (power_w) ; le cloud ne la fournit pas (0).
        # L'énergie écrite est le cumul monotone construit par _energy_feed,
        # jamais un relevé brut. Dirty-check via _update_if_changed.
        outdoor_totals = {}
        outdoor_watts = {}
        carriers = self._group_carriers()
        settings = self._power_correction()
        for unit in self.list_units:
            watts = int(unit.get('power_w') or 0)
            total = unit.get('energy_total')
            sn = unit.get('outdoor_sn') or "?"
            mac = self._mac_key(unit)
            if sn in carriers and mac not in carriers[sn]:
                # Multi-split dont la mesure est portée par une autre unité :
                # celle-ci ne mesure rien (seul le pas d'arrondi de 100 Wh
                # avance). Son compteur est figé et elle n'entre plus dans le
                # total du groupe.
                continue
            outdoor_watts[sn] = outdoor_watts.get(sn, 0) + watts
            if total is None:
                # Aucune source n'a encore parlé pour cette clim : on ne touche
                # ni à son compteur ni à celui de son groupe extérieur.
                continue
            outdoor_totals[sn] = outdoor_totals.get(sn, 0.0) + total
            self._write_energy(self._energy_slot(unit), watts, total)
        for j, sn in enumerate(self._outdoor_order()):
            if sn not in outdoor_totals:
                continue
            # Ne touche que la puissance, jamais le cumul kWh. Le mode se juge
            # sur TOUTES les clims du groupe : l'unité porteuse peut être à
            # l'arrêt pendant qu'une autre fait tourner le compresseur.
            raw_w = outdoor_watts.get(sn, 0)
            if settings is None:
                watts_out = max(0, round(raw_w - self.OUTDOOR_POWER_OFFSET_W, 2))
            else:
                watts_out = power_correction.apply(raw_w, settings, power_correction.group_mode(
                    [u for u in self.list_units if (u.get('outdoor_sn') or "?") == sn]))
            u_out = self.ENERGY_UNIT_OUTDOOR_BASE + j
            # Le compteur de groupe ne doit jamais reculer (sinon le total
            # journalier de Domoticz est faux). Au démarrage, ou quand la
            # règle change (une porteuse vient d'être détectée), on repart de
            # la valeur en base et on n'ajoute que les progressions.
            mode = sn in carriers
            if self.group_offsets.get(sn, (None,))[0] != mode:
                base = self._device_energy_wh(u_out) or 0.0
                self.group_offsets[sn] = (mode, max(0.0, base - outdoor_totals[sn]))
            self._write_energy(u_out, watts_out,
                               outdoor_totals[sn] + self.group_offsets[sn][1])
        self._sync_outdoor_temp()

    # Modes MELCloud faisant tourner le compresseur : 1 Chauffage, 2 Sec,
    # 3 Froid, 8 Auto. 7 (Ventilation) ne le démarre pas.
    _COMPRESSOR_MODES = (1, 2, 3, 8)

    @classmethod
    def _outdoor_temp_usable(cls, power, op_mode, temp):
        """La température extérieure lue est-elle exploitable ?

        Le capteur est dans le groupe extérieur : la valeur n'a de sens que si
        le compresseur tourne, donc unité ALLUMÉE et mode autre que ventilation
        seule. Sinon les unités rendent une valeur d'absence, et celle-ci
        dépend du modèle : -63,5 sur MFZ-KT25VG et MSZ-AY35VGK, mais **0** sur
        MSZ-LN25VG2. Un filtre portant sur la valeur ne peut donc pas suffire,
        0 °C étant une température d'hiver parfaitement crédible : c'est la
        SITUATION qui tranche, pas le nombre.

        Le garde-fou de plausibilité reste en second rideau.
        """
        if temp is None:
            return False
        try:
            t = float(temp)
        except (TypeError, ValueError):
            return False
        if not (-40.0 <= t <= 60.0):
            return False
        if not power:
            return False
        try:
            return int(op_mode) in cls._COMPRESSOR_MODES
        except (TypeError, ValueError):
            return False

    def _sync_outdoor_temp(self):
        # Écrit la température extérieure de chaque groupe extérieur. La valeur
        # est mesurée par le groupe et relayée par les unités intérieures : on
        # prend donc la première unité du groupe qui en rend une. Aucune unité
        # ne parle encore, ou capteur absent (valeur None) -> on ne touche pas
        # au device plutôt que d'afficher un 0 trompeur.
        by_outdoor = {}
        for unit in self.list_units:
            temp = unit.get('outdoor_temp')
            if temp is None:
                continue
            sn = unit.get('outdoor_sn') or "?"
            by_outdoor.setdefault(sn, float(temp))
        for j, sn in enumerate(self._outdoor_order()):
            if sn not in by_outdoor:
                continue
            u = self.TEMP_UNIT_OUTDOOR_BASE + j
            if u not in Devices:
                continue
            # Garde-fou : n'écrire que dans un device de type Température. Sans
            # lui, une plage d'Unit mal choisie écrase silencieusement le device
            # d'un autre usage (c'est arrivé : 200 était déjà LOCK_UNIT_BASE).
            if int(getattr(Devices[u], 'Type', 0)) != 80:
                Domoticz.Error("Plugin : Unit {} n'est pas un device Température, "
                               "écriture de la température extérieure annulée.".format(u))
                continue
            self._update_if_changed(Devices[u], 0, "{:.1f}".format(by_outdoor[sn]))

    def _write_energy(self, u, watts, wh):
        # Écrit un compteur kWh avec un dernier garde-fou : ne jamais publier
        # une énergie inférieure à celle déjà en base. Couvre les cas où l'état
        # en mémoire repart de zéro (redémarrage du plugin, clim ajoutée) alors
        # que Domoticz, lui, a gardé le cumul.
        if u not in Devices:
            return
        base = self._device_energy_wh(u)
        if base is not None and wh < base:
            wh = base
        self._update_if_changed(Devices[u], 0, "{};{:.0f}".format(watts, wh))

    def melcloud_set_json(self, unit, flag):
        if self._local_only() or unit.get('id') is None:
            # Clim inconnue du cloud (trouvée en local) ou local seul : pas de
            # secours possible, la commande est perdue.
            Domoticz.Error("Local : {} injoignable, commande non envoyée (pas de "
                           "secours cloud en mode local seul)".format(unit.get('name')))
            return False
        # S'assurer qu'on a des types propres
        payload = {
            "DeviceID": int(unit["id"]),
            "EffectiveFlags": int(flag),
            "HasPendingCommand": True,
            "Power": bool(unit.get("power", False)),
        }

        # N'envoyer OperationMode que si le flag le positionne aussi (2)
        if (flag & 2) and unit.get("op_mode", None) not in ("", None):
            payload["OperationMode"] = int(unit["op_mode"])

        if unit.get("set_temp", None) not in ("", None) and (flag & 4):
            payload["SetTemperature"] = float(unit["set_temp"])

        if unit.get("set_fan", None) not in ("", None) and (flag & 8):
            payload["SetFanSpeed"] = int(unit["set_fan"])

        if unit.get("vaneH", None) not in ("", None) and (flag & 256):
            payload["VaneHorizontal"] = int(unit["vaneH"])

        if unit.get("vaneV", None) not in ("", None) and (flag & 16):
            payload["VaneVertical"] = int(unit["vaneV"])

        data = json.dumps(payload, separators=(",", ":"))
        payload_json = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        Domoticz.Debug("Cloud : envoi JSON SET : {}".format(payload_json))
        self.melcloud_send_data_json(self.melcloud_urls["set_unit"], data, "SET")
        return True

    def melcloud_get_unit_info(self, unit):
        now = time.time()
        device_id = unit.get('id')

        last = self.unit_info_last_ts.get(device_id, 0)
        if (now - last) < self.unit_info_min_interval:
            Domoticz.Debug("Cloud : UNIT_INFO ignoré (rate-limit) pour DeviceID {} (delta {:.2f}s)".format(device_id, now - last))
            return True

        self.unit_info_last_ts[device_id] = now

        url = self.melcloud_urls["unit_info"] + "?id=" + str(unit['id']) + "&buildingID=" + str(unit['building_id'])
        self.melcloud_send_data(url, None, "UNIT_INFO")
        return True

    def _update_if_changed(self, dev, nValue, sValue, Image=None):
        # N'écrit le device que si nValue/sValue changent réellement : évite de
        # re-déclencher les scripts dzVents (et donc des SET vers MelCloud) à
        # chaque interrogation alors que rien n'a bougé. Ceinture-bretelles anti-boucle.
        # L'icône est comparée aussi : après un changement d'IDs d'icônes (pack
        # embarqué, icônes supprimées/recréées), un device à valeur stable doit
        # quand même recevoir sa nouvelle icône.
        sValue = str(sValue)
        try:
            if dev.nValue == nValue and str(dev.sValue) == sValue:
                if Image is None or getattr(dev, 'Image', None) == Image:
                    return
        except Exception:
            pass
        if Image is None:
            dev.Update(nValue=nValue, sValue=sValue)
        else:
            dev.Update(nValue=nValue, sValue=sValue, Image=Image)

    def _update_room_temp(self, unit):
        # Met à jour uniquement le device "Room Temp" (id 6) de l'unité, sans
        # toucher au reste. Utilisé quand la trame est rejetée (voir onMessage).
        u = self.list_switchs[5]["id"] + unit["idoffset"]
        if u in Devices:
            dev = Devices[u]
            self._update_if_changed(dev, dev.nValue, str(unit['room_temp']))

    def _write_mode_debounced(self, unit, dev, nValue, sValue, Image=None):
        # Anti-rebond sur le SEUL device surveillé par dzVents (Mode) : on ne
        # change sa valeur que si elle est confirmée sur 2 lectures de suite.
        # Un rebond MelCloud (valeurs alternées) n'est jamais confirmé -> pas de
        # flapping ni de boucle dzVents. Un vrai changement passe à la 2e interrogation.
        key = (nValue, str(sValue))
        if '_mode_applied' not in unit:
            # 1er passage : on s'aligne sur l'état actuel du device (pas de
            # latence inutile si la valeur lue correspond déjà à l'affichage).
            try:
                unit['_mode_applied'] = (dev.nValue, str(dev.sValue))
            except Exception:
                unit['_mode_applied'] = None
        if key == unit.get('_mode_applied'):
            unit['_mode_pending'] = key
            return  # déjà affiché, rien à faire
        if key == unit.get('_mode_pending'):
            # même valeur 2x de suite -> on confirme et on applique
            unit['_mode_applied'] = key
            self._update_if_changed(dev, nValue, str(sValue), Image)
        else:
            # nouveau candidat -> on attend une 2e confirmation, on n'écrit pas
            unit['_mode_pending'] = key
            Domoticz.Debug("Plugin : mode debounce {0} : '{1}' en attente de confirmation".format(unit['name'], sValue))

    def domoticz_sync_switchs(self, unit):
        # Garantit d'abord que les devices de l'unité existent : l'utilisateur
        # peut en avoir supprimé côté Domoticz, et on accède ensuite à Devices[...]
        # sans garde. Les recréer ici évite un KeyError qui casserait onHeartbeat.
        self._ensure_unit_devices(unit)
        # Valeur par défaut en cas de problème
        setDomFan = 0
        setDomTemp = 0
        setDomVaneH = 0
        setDomVaneV = 0
        if unit['next_comm'] is not False:
            Devices[self.list_switchs[6]["id"]+unit["idoffset"]].Update(nValue=1, sValue=str(unit['next_comm']))
        else:
            if unit['power']:
                switch_value = 1
                for level, mode in self.domoticz_levels["mode"].items():
                    if mode == unit['op_mode']:
                        setModeLevel = level
            else:
                switch_value = 0
                setModeLevel = '0'
            for level, pic in self.domoticz_levels["mode_pic"].items():
                if level == setModeLevel:
                    setPicID = pic
                    mode_dev = Devices[self.list_switchs[0]["id"]+unit["idoffset"]]
                    if unit.get('_src') == 'local':
                        # Données LOCALES = temps réel fiable : écriture directe
                        # (le debounce ne sert qu'à filtrer les snapshots périmés
                        # du cloud). On aligne l'état du debounce pour un éventuel
                        # retour au chemin cloud sans latence parasite.
                        self._update_if_changed(mode_dev, switch_value, setModeLevel, setPicID)
                        unit['_mode_applied'] = (switch_value, str(setModeLevel))
                        unit['_mode_pending'] = unit['_mode_applied']
                    else:
                        # Mode = SEUL device surveillé par dzVents -> écriture avec
                        # anti-rebond (confirmation sur 2 lectures) pour tuer tout
                        # flapping résiduel. Les autres devices s'écrivent directement.
                        self._write_mode_debounced(unit, mode_dev,
                                                   switch_value, setModeLevel, setPicID)
            for level, fan in self.domoticz_levels["fan"].items():
                if fan == unit['set_fan']:
                    setDomFan = level

            for level, pic in self.domoticz_levels["fan_pic"].items():
                if level == setDomFan:
                    setPicID = pic
                    self._update_if_changed(Devices[self.list_switchs[1]["id"]+unit["idoffset"]],
                                            switch_value, setDomFan, setPicID)

            self._update_if_changed(Devices[self.list_switchs[2]["id"]+unit["idoffset"]],
                                    switch_value, str(unit['set_temp']))

            for level, vaneH in self.domoticz_levels["vaneH"].items():
                if vaneH == unit['vaneH']:
                    setDomVaneH = level

            my_id = self.list_switchs[3]["id"]+unit["idoffset"]
            Domoticz.Debug("Plugin : mise à jour du device " + str(my_id) + " (vanne horizontale).")
            for level, pic in self.domoticz_levels["vaneH_pic"].items():
                if level == setDomVaneH:
                    setPicID = pic
                    self._update_if_changed(Devices[self.list_switchs[3]["id"]+unit["idoffset"]],
                                            switch_value, setDomVaneH, setPicID)

            setDomVaneV = None
            for level, vaneV in self._vaneV_levels(unit).items():
                if vaneV == unit['vaneV']:
                    setDomVaneV = level
            if setDomVaneV is not None:
                self._update_if_changed(Devices[self._vaneV_device_unit(unit)],
                                        switch_value, setDomVaneV,
                                        self._vaneV_icon_id(unit, setDomVaneV))

            self._update_if_changed(Devices[self.list_switchs[5]["id"]+unit["idoffset"]],
                                    switch_value, str(unit['room_temp']))


global _plugin
_plugin = BasePlugin()


def onStart():
    """ Au démarrage """
    global _plugin
    _plugin.onStart()


def onStop():
    global _plugin
    """ À l'arrêt """
    _plugin.onStop()


def onConnect(Connection, Status, Description):
    global _plugin
    """ À la connexion """
    _plugin.onConnect(Connection, Status, Description)


def onMessage(Connection, Data):
    global _plugin
    """ À la réception d'un message """
    _plugin.onMessage(Connection, Data)


def onCommand(Unit, Command, Level, Hue):
    global _plugin
    """ Sur commande """
    _plugin.onCommand(Unit, Command, Level, Hue)


def onNotification(Name, Subject, Text, Status, Priority, Sound, ImageFile):
    """ Sur notification """
    global _plugin
    _plugin.onNotification(Name, Subject, Text, Status, Priority, Sound, ImageFile)


def onDisconnect(Connection):
    """ À la déconnexion """
    global _plugin
    _plugin.onDisconnect(Connection)


def onHeartbeat():
    """ Battement (heartbeat) """
    global _plugin
    _plugin.onHeartbeat()


# Tests hors Domoticz : voir tests/ (stub Domoticz.py + test_plugin_local.py,
# harnais lecture seule contre les clims réelles). Non déployés sur le Minix.
