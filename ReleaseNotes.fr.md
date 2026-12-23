# Release Notes — domoticz-python-melcloud

*[🇬🇧 English](ReleaseNotes.md) · **🇫🇷 Français***

## v2.2.20 — 2026-12-23 (Bastien1307, Claude)

- **Coefficient d'énergie (kWh) par clim.** Sur certaines clims, le compteur lu par le
  plugin avance beaucoup moins que le rapport MELCloud (`EnergyCorrectionActive` = True côté
  MELCloud). Un coefficient se règle maintenant pour chaque clim, avec
  `python3 power_correction.py` ou directement dans `power_correction.json` :
  `{"energy": {"Bureau": 5.75}}` (nom de la clim ou adresse MAC).
- Seuls les nouveaux kWh sont multipliés, l'historique ne change pas. Le compteur du groupe
  extérieur suit. La puissance (W) n'est pas concernée. Sans réglage, rien ne change.

## v2.2.19 — 2026-12-22 (Bastien1307, Claude)

- **Correction : erreur "JSONtoPython Parse Error" sur `units_cache`** dans le journal, avec
  Domoticz 2026.1 et versions précédentes. Le cache du plugin (unités, adresses IP, repères
  des compteurs) y était illisible, donc perdu à chaque redémarrage.
- Un cache abîmé est réécrit tout seul. L'erreur peut encore apparaître au premier
  démarrage, avant cette réécriture. Un cache lisible est conservé à la mise à jour.

## v2.2.18 — 2026-12-22 (Bastien1307, Claude)

- **Correction de puissance par mode.** La puissance annoncée par les clims peut dépasser
  celle d'un vrai compteur d'énergie. Un décalage et un facteur se règlent maintenant pour
  chaque mode (arrêt, chauffage, froid, sec, ventilation, auto). Lancer
  `python3 power_correction.py` dans le dossier du plugin et répondre aux questions, sans
  redémarrage.
- Les réglages sont dans `power_correction.json`, que les mises à jour ne touchent pas.
  Sans ce fichier, rien ne change. `OUTDOOR_POWER_OFFSET_W` dans `plugin.py` marche
  toujours, mais il est ignoré dès que le fichier existe.
- Seule la puissance (W) du groupe extérieur est corrigée, pas son compteur (kWh).
- **Correction : les compteurs d'énergie ne plantent plus quand la couche locale ne peut
  pas être chargée** (apparu en v2.2.17).

## v2.2.17 — 2026-12-21 (Bastien1307, Claude)

- **Nouveau mode "local seul", sans aucun compte MELCloud.** Dans "Refresh interval
  web (cloud)", choisir **Local only**. Le plugin ne se connecte plus jamais au cloud,
  même pas au démarrage. Il cherche lui-même les adaptateurs WiFi des clims sur le
  réseau local (moins d'une minute par sous-réseau, 64 adresses testées à la fois),
  puis crée leurs devices. Retrouver un adaptateur qui a changé d'adresse est aussi
  rapide.
- **Email et mot de passe deviennent facultatifs** (ils restent nécessaires dans les
  autres modes). Le formulaire n'est relu qu'au redémarrage complet de Domoticz.
- **Ce qu'on perd sans le cloud.** Les clims trouvées ainsi n'ont pas de nom (elles
  s'appellent "Clim" suivi des 4 derniers caractères de leur MAC, à renommer dans
  Domoticz), pas de secours cloud si l'adaptateur ne répond plus, et pas de mode
  vacances. Le plugin ne sait pas non plus quelles clims partagent un groupe
  extérieur (multi-split) : chaque clim a son propre compteur de groupe.
- **Clim ajoutée plus tard** : elle est trouvée au redémarrage suivant du plugin. Si
  aucune clim n'est trouvée, la recherche recommence toutes les heures.
- Une installation existante peut passer en local seul sans rien perdre : les clims
  déjà connues (nom, devices, compteurs) sont reprises telles quelles.
- Pensez à activer "Accept new Hardware Devices" le temps de la première recherche.
- **Correction : un champ Language vide ne fait plus planter la connexion au cloud**
  (l'anglais est pris à la place).
- **Les consignes hors plage sont maintenant écrêtées.** Une clim ignore sans rien
  dire une consigne hors de sa plage, et avec elle tous les autres réglages envoyés
  en même temps. Le plugin borne désormais la consigne selon le mode (chaud 10–31 °C,
  froid/sec/auto 16–31 °C), le note dans le log et aligne le device Domoticz sur la
  valeur envoyée.
- **Compteurs multi-split.** Quand une unité intérieure porte la mesure de tout son
  groupe extérieur (détecté depuis la v2.2.8), le compteur du groupe suit désormais
  cette seule unité, et le compteur des unités qui ne mesurent rien est figé (fini
  les 100 Wh fictifs par jour). Le compteur du groupe ne recule jamais. Les
  installations où chaque unité mesure ne changent pas.

## v2.2.16 — 2026-12-21 (Bastien1307, Claude)

- **Nouvel interrupteur "Mode vacances", un par bâtiment MELCloud.** Marche active
  tout de suite le mode vacances défini dans MELCloud, Arrêt le coupe. MELCloud exige
  une date de fin, Marche la fixe donc à un an (en pratique le mode dure jusqu'à ce
  que vous le coupiez).
- **Cloud uniquement.** MELCloud n'offre aucun équivalent en local. Avec le cloud
  coupé (paramètre "Refresh interval web (cloud)" sur Off), l'interrupteur est refusé et revient à son
  état précédent, avec une explication dans le log. Même chose si MELCloud rejette
  la demande.
- **Suit les changements faits dans l'appli MELCloud** (mode vacances réglé sur tout
  le bâtiment, pas clim par clim). L'état est relu au démarrage
  et à chaque rafraîchissement de l'énergie par le cloud (toutes les 30 min, mais
  seulement si au moins une clim n'est pas joignable en local).
- Merci à manjh pour la demande.

## v2.2.15 — 2026-08-30 (Bastien1307, Claude)

- **Température extérieure : plus de fausse valeur quand la climatisation est à
  l'arrêt.** La version précédente écartait les valeurs aberrantes, en s'appuyant sur
  le fait que les unités rendent −63,5 °C quand elles n'ont rien à dire. Sauf que cette
  valeur d'absence dépend du modèle : sur MSZ-LN25VG2, c'est **0**. Et 0 °C, en hiver,
  est une température parfaitement crédible : aucun filtre portant sur le nombre ne
  peut la démasquer.
- **Le plugin ne juge donc plus la valeur, il juge la situation.** Le capteur étant
  dans le groupe extérieur, la mesure n'a de sens que si le compresseur tourne. Elle
  n'est retenue que si l'unité est allumée et dans un mode qui le fait démarrer,
  autrement dit pas en ventilation seule. Le contrôle de plausibilité reste en second
  rideau.
- **Hors de ces conditions, la dernière valeur connue est conservée.** Domoticz n'a pas
  d'état « inconnu » pour une température, un tel device contient toujours un nombre.
  C'est sa date de dernière mise à jour qui renseigne : une valeur qui date de trois
  heures se repère, un faux zéro réécrit à chaque interrogation, non. Un device tout
  neuf affichera 0 °C jusqu'au premier démarrage du compresseur.
- Merci à andrehj, dont les unités ont révélé le cas.

## v2.2.14 — 2026-08-29 (Bastien1307, Claude)

- **Température extérieure : plus de valeur aberrante.** Le device pouvait afficher
  −63,5 °C. Le décodage ne neutralisait que la valeur sentinelle −64 exactement, alors
  que certaines unités rendent la valeur voisine quand la température extérieure n'est
  pas disponible. Vérifié sur MFZ-KT25VG et MSZ-AY35VGK. Le plugin ne retient plus
  qu'une valeur comprise entre −40 et 60 °C, côté local comme côté cloud ; en dehors,
  rien n'est écrit et le device garde sa dernière valeur connue.
- **Conséquence :** sur les unités qui ne remontent pas cette mesure, le device reste
  simplement vide, au lieu d'afficher un froid polaire.
- **À savoir, vérifié en réel :** la température extérieure n'est disponible que
  lorsque le **groupe extérieur tourne réellement**. Climatisation à l'arrêt, ou en
  ventilation seule, le compresseur ne démarre pas et l'unité ne fournit aucune mesure.
  Le device conserve alors sa dernière valeur connue, qui peut donc dater. Ce n'est pas
  un capteur météo, c'est la température vue par la machine quand elle fonctionne.

## v2.2.13 — 2026-08-29 (Bastien1307, Claude)

- **Correctif de la 2.2.12 : la température extérieure visait des numéros d'unité déjà
  pris.** Le device était prévu à partir de l'Unit 200, or cette plage est celle des
  sélecteurs « Verrou télécommande ». Conséquence : le device de température n'était
  jamais créé, puisque le numéro était déjà occupé, et la température était écrite
  par-dessus le verrou de la première climatisation. La plage passe à 170 et suivants,
  entre les compteurs du groupe extérieur et les verrous.
- **Garde-fou ajouté.** Le plugin refuse désormais d'écrire une température ailleurs
  que dans un device de type Température, et le signale dans le journal. Une plage mal
  choisie ne peut plus abîmer un device d'un autre usage en silence.
- **Si vous avez installé la 2.2.12 :** vérifiez vos sélecteurs de verrou télécommande.
  Le plugin les remet à jour de lui-même à la lecture suivante ; si l'un d'eux reste
  incohérent, supprimez-le, il sera recréé au redémarrage du matériel.

## v2.2.12 — 2026-08-29 (Bastien1307, Claude)

- **Température extérieure.** Un device par groupe extérieur affiche désormais la
  température mesurée dehors. Elle vient en priorité du **local** : le capteur est
  celui du groupe extérieur, relayé par les unités intérieures, et `pymitsubishi` la
  décodait déjà sans que le plugin l'expose. À défaut, le champ `OutdoorTemperature`
  du cloud prend le relais quand le modèle le fournit. Tant qu'aucune unité du groupe
  ne rend de valeur, rien n'est écrit, plutôt que d'afficher un 0 trompeur.
- **Aucune installation existante n'est décalée.** Le device occupe une plage d'Unit
  dédiée (200 et suivants), comme les compteurs kWh. L'ajouter à la liste des devices
  par clim aurait décalé les numéros d'unité de toutes les installations en place.
- **Correction annexe :** la puissance corrigée par `OUTDOOR_POWER_OFFSET_W` est
  arrondie à deux décimales. L'offset accepte les valeurs décimales (13.25 par
  exemple), et sans cet arrondi on pouvait voir passer des valeurs à rallonge.

## v2.2.11 — 2026-08-16 (Bastien1307, Claude)

- **Le sélecteur ne revient plus en arrière après une commande locale.** On changeait
  le mode depuis Domoticz, l'affichage revenait à l'ancienne valeur quelques secondes
  plus tard, puis se calait sur la bonne un cycle ou deux après. La commande, elle,
  était bien partie : le compte à rebours de l'interrogation locale tourne seul, sans
  se soucier des commandes. Envoyée juste avant son échéance, une commande était donc
  relue avant que l'adaptateur ait eu le temps de l'appliquer, et le plugin réécrivait
  l'ancien état par-dessus le device. Le symptôme était aléatoire par nature, le délai
  dépendant de l'endroit où la commande tombait dans le cycle, et d'autant plus
  visible que l'adaptateur est lent à confirmer. Désormais, toute commande locale
  acceptée repousse la relecture suivante d'un cycle complet, au lieu de laisser courir
  un reliquat qui pouvait être nul. L'intervalle choisi reste respecté, il n'y a pas de
  délai minimum imposé. Merci à andrehj pour le signalement et pour la trace de log qui
  a permis d'identifier la cause.

## v2.2.10 — 2026-08-16 (Bastien1307, Claude)

- **Correction de puissance du groupe extérieur (réglage manuel, désactivé par
  défaut).** Sur plusieurs multi-splits, la somme des puissances annoncées par
  les unités intérieures dépasse ce que mesure un vrai compteur d'énergie sur
  l'alimentation du groupe, d'un écart qui semble constant : environ 13 à 14 W,
  aussi bien à l'arrêt qu'en marche, mesuré sur un MXZ-2F42VF3 avec un compteur
  ABB MID. La constante `OUTDOOR_POWER_OFFSET_W`, en tête de la section des
  compteurs kWh dans `plugin.py`, est retranchée au total publié pour le groupe
  extérieur. Elle vaut **0**, donc rien ne change pour personne tant qu'on n'y
  touche pas. Elle n'est volontairement **pas** exposée dans la page matériel :
  la piste n'est pas encore validée, et une valeur saisie là serait prise pour
  un réglage établi. Qui veut l'essayer modifie la valeur dans le code et
  redémarre Domoticz, en sachant qu'une mise à jour par git l'écrasera. À noter
  aussi : seule la **puissance instantanée** est corrigée, pas le compteur
  d'énergie en kWh, qui est construit à partir des relevés d'énergie et non de
  cette puissance.

## v2.2.9 — 2026-08-16 (Bastien1307, Claude)

- **Plus aucun texte français figé côté utilisateur.** Le device « Unit Infos »
  affichait « Commande locale à … » en français quelle que soit la langue choisie,
  alors que sa voisine « Prochaine synchro à … » suivait bien le paramètre
  *Language*. Deux libellés de la fenêtre de configuration (le device témoin de
  connexion Internet et la température distante) étaient également restés en
  français. C'est corrigé, et l'ensemble des libellés a été passé en revue.
- **Les logs restent en français, c'est volontaire.** Ils servent au diagnostic
  quand un problème est remonté : les avoir dans une seule langue évite d'avoir à
  deviner ce que l'utilisateur a vu à l'écran. Si un message vous bloque,
  demandez, il sera traduit.
- **Modes renommés selon le vocabulaire MELCloud.** Le sélecteur *Mode* passe de
  `Off|Warm|Cold|Vent|Dry|Auto`, hérité du plugin d'origine, à
  **`Off|Heating|Cooling|Fan|Drying|Auto`**. « Warm » et « Cold » n'étaient pas
  les termes d'une climatisation.
- **Les installations existantes en profitent aussi.** Un device déjà créé ne
  repasse jamais par la création : le plugin met donc à jour les libellés du
  sélecteur *Mode* en place. Il ne touche **que** les sélecteurs portant encore
  les libellés d'origine — un sélecteur que vous auriez personnalisé est laissé
  intact.
- **Vos scripts ne sont pas affectés**, à une réserve près. Seuls les **libellés**
  changent : les niveaux (0, 10, 20…) et leur ordre sont identiques. En revanche,
  un script qui compare le **texte** du niveau plutôt que sa **valeur** cesserait
  de fonctionner — c'est le moment de le corriger.
- **En français, rien ne change à l'écran** : « Warm » était déjà traduit par
  « Chauffage » et « Cold » par « Refroidissement ». Seul l'anglais était fautif.

## v2.2.8 — 2026-08-14 (Bastien1307, Claude)

- **Rien ne change à l'écran.** Cette version observe et journalise, elle ne
  modifie aucun device et aucune valeur affichée.
- **Le constat.** Sur un multi-split, la consommation du groupe extérieur peut
  être portée **entièrement par une seule unité intérieure**. Mesuré sur du
  matériel réel : l'unité du séjour, pourtant **éteinte**, déclarait 887 W
  pendant que celle de la chambre tournait, et cette dernière annonçait 0 W. Le
  compteur de la chambre n'avance alors que par le pas d'arrondi de 100 Wh, une
  consommation qui n'existe pas et qui entre en plus dans le total du groupe,
  lequel est une somme. Sur d'autres installations chaque unité mesure
  correctement, donc aucune règle en dur ne convient.
- **Ce que fait cette version.** Deux marqueurs par clim, écrits dans le
  journal la première fois qu'ils sont observés : `measures`, l'unité a déjà
  déclaré une puissance non nulle, et `carries_group`, elle en déclare une alors
  qu'elle est à l'arrêt, signature de l'unité porteuse.
- **Pourquoi observer avant d'agir.** Une unité qui n'a jamais tourné n'a rien
  prouvé, et se tromper reviendrait à figer ou supprimer un compteur légitime.
  Les marqueurs sont donc collectés d'abord, exploités dans une version
  suivante.
- **Persistance.** Ils sont stockés par adresse MAC, séparément du cache des
  unités, que la découverte cloud reconstruit entièrement à chaque fois.

## v2.2.7 — 2026-08-14 (Bastien1307, Claude)

- **Puissance figée après une perte du LAN, corrigé.** Quand une clim cessait de
  répondre en local, le plugin passait simplement à la suivante et le device
  gardait le dernier watt lu, indéfiniment. Une clim débranchée pouvait donc
  afficher 900 W en permanence.
- **Pourquoi le cloud ne rattrapait pas.** Il prend bien le relais pour l'état,
  mais MELCloud ne fournit aucune puissance instantanée : il n'y avait donc
  personne pour corriger la valeur.
- **Ce qui change.** La puissance est remise à **0** dès que l'unité est
  déclarée non saine, c'est-à-dire après le seuil d'échecs de la couche locale,
  pas au premier raté, pour ne pas faire clignoter la valeur sur une simple
  interrogation perdue. Une ligne de journal l'annonce.
- **L'énergie cumulée n'est pas touchée.** C'est un total, il reste valable
  quand la clim est injoignable.

## v2.2.6 — 2026-08-14 (Bastien1307, Claude)

- **La version du plugin est visible.** Elle est intégrée au nom du plugin
  (« MELCloud plugin v2.2.6 »), c'est-à-dire au type de matériel affiché par
  Domoticz dans *Réglages → Matériel*, et une ligne de journal l'annonce au
  démarrage : `Plugin : MELCloud v2.2.6 — démarrage`.
- **Pourquoi pas un champ dans les paramètres.** Domoticz ne propose pas de
  champ de texte en lecture seule dans le formulaire de configuration, et les
  six champs disponibles (Mode1 à Mode6) sont déjà utilisés.
- **Rien à faire côté installation.** Le matériel existant est identifié par la
  clé `MELCloud`, pas par le nom affiché : le renommage ne casse aucune
  configuration en place.
- **Lien « Wiki URL » corrigé.** Il menait à la page du wiki Domoticz, qui
  documente le plugin d'origine et non ce fork. Il pointe maintenant vers le
  dépôt <https://github.com/Bastien1307/domoticz-python-melcloud>. Le lien
  « External URL » reste sur melcloud.com, le service piloté.

## v2.2.5 — 2026-08-13 (Bastien1307, Claude)

- **Icônes de balayage : faute de frappe corrigée.** Les trois icônes de position
  « Swing » portaient un nom de base fautif — `ClimGaucheDroiteOcillation`,
  `ClimHautBasOcillation`, `ClimVerticaleOcillation` — au lieu de
  **Oscillation**. Nom, archive et images internes sont désormais corrects.
- **Mise à jour d'une installation existante.** Les anciennes icônes ne sont pas
  reconnues sous leur nouveau nom : le plugin charge donc les nouvelles au
  démarrage, et les devices basculent dessus tout seuls (l'icône est réaffectée
  à chaque synchronisation, aucun identifiant n'est figé). Les trois anciennes
  restent en base, **orphelines** ; elles se suppriment à la main dans
  *Configuration → Plus d'options → Icônes personnalisées*. Rien d'autre à faire.
- **Consoles au sol (MFZ\*) : vanne verticale limitée à 4 positions.** MELCloud
  ne distingue pas les consoles des autres modèles et propose le même sélecteur
  `1..5` à tout le monde, alors qu'une console n'a que **4** positions
  physiques. La position **5 est désormais rabattue sur la 4**, à l'envoi comme
  à la lecture (cloud, unité en local, appli Mitsubishi). Les autres modèles ne
  sont pas touchés et conservent leurs 5 positions.
- **Nouvelles installations : le « 5 » disparaît.** Le device de vanne verticale
  d'une console est désormais créé avec **six** entrées — `1|2|3|4|Swing|Auto` —
  au lieu de sept. Plus de position fantôme dans l'interface.
- **Installations existantes : rien ne bouge.** Domoticz ne permet pas de
  retirer un niveau d'un device déjà créé, et le plugin ne touche pas à ce qui
  existe. Les deux géométries coexistent donc : le plugin lit les niveaux du
  device **réel** et en déduit son mapping, au lieu de le supposer. Concrètement,
  sur un sélecteur à sept entrées, `Swing` reste au niveau 50 et `Auto` au 60 ;
  sur un sélecteur à six, ils sont aux niveaux 40 et 50. Vos scripts existants
  ne sont pas affectés.
- **Retirer le « 5 » sur une console déjà installée (facultatif).** Le plugin
  s'appuyant sur les niveaux du device, vous pouvez le faire vous-même :
  *Configuration → Matériel → Devices*, éditer le sélecteur
  *&lt;nom&gt; - Vane Vertical* et supprimer la ligne « 5 ». Domoticz renumérote
  les niveaux restants, et le plugin suit sans rien de plus à faire — pas besoin
  de supprimer le device ni de perdre son historique. Le sélecteur peut afficher
  une position incohérente jusqu'à la synchronisation suivante, qui la recale.
- **Et si on choisit quand même « 5 ».** Sur un sélecteur hérité à sept entrées,
  c'est toujours possible : la commande part en position 4 et le sélecteur
  revient immédiatement sur « 4 », avec une ligne de log qui l'explique. Un
  sélecteur resté sur « 5 » se replacera sur « 4 » à la première synchronisation.
  Attention si vous pilotez une console par script : la commande est acceptée,
  mais la valeur **relue** sera celle de la position 4.

## v2.2.4 — 2026-08-12 (Bastien1307, Claude)

- **Compteurs kWh : total journalier corrigé.** Dans l'onglet **Compteurs**, la
  consommation du jour était fausse (souvent 0) alors que l'onglet **Devices**
  affichait le bon total. Cause : le **local** et le **cloud** exposent deux
  totalisateurs **distincts** — le cloud est en retard (l'unité ne pousse ses
  données à MELCloud que par intervalles) et le local est arrondi à
  l'hectowatt-heure. Les deux écrivaient dans le même device, si bien que chaque
  relevé cloud faisait **reculer** le compteur ; or Domoticz calcule le total du
  jour à partir de la progression du compteur, qu'un recul met à zéro.
- **Une seule source par climatisation.** Le **local est prioritaire** : tant
  qu'il répond, il est la source du compteur et le cloud n'y touche pas. Le
  cloud n'alimente que les clims que le local ne sert pas (installation en cloud
  seul, module Wi-Fi injoignable). Plus d'alternance entre deux compteurs.
- **Compteur monotone.** On n'expose plus un relevé brut mais un **cumul**,
  auquel on n'ajoute que les **progressions de la source active**. Un changement
  de source repose simplement une nouvelle référence : ni saut, ni trou dans la
  consommation.
- **Garde-fou.** Aucune écriture ne peut être inférieure au cumul déjà en base —
  un redémarrage du plugin ou l'ajout d'une clim ne peut plus faire reculer un
  compteur. Une clim **sans compteur de consommation** (0 Wh) n'écrase plus le
  cumul existant.

## v2.2.3 — 2026-07-19 (Bastien1307, Claude)

- **Uniformisation complète des préfixes de logs.** Chaque ligne annonce
  maintenant sa **source/nature** :
  - « **Cloud :** » — connexion, découverte, lecture des unités/énergie, backoff,
    erreurs HTTP, **gating Internet** (il ne concerne que le cloud) ;
  - « **Local :** » — poll local, découverte IP, température distante, verrou
    télécommande ;
  - « **Cache :** » — chargement/persistance du cache ;
  - « **Icônes :** » — résolution des icônes ;
  - « **Action :** » — commande venue de **Domoticz** (sens Domoticz → clim) ;
  - « **Plugin :** » — cycle de vie (arrêt), création de devices, reflets internes.
- **Commandes** : la ligne d'**envoi** porte la **source réellement utilisée** :
  « Local : commande envoyée … » si le local prend la main, sinon « Cloud :
  commande envoyée … » (la trace de bascule vers le cloud, qui manquait, a été
  ajoutée).
- Nettoyage d'un log debug cryptique hérité (« … infos 2. » → « mise à jour du
  device N (vanne horizontale) »).
- **Nettoyage de code** : 2 lignes de code commentées obsolètes supprimées. Le
  callback `onNotification` (jamais exploité) est **conservé** pour la complétude
  de l'interface de plugin, mais passé en `Debug` (préfixe « Plugin : »), donc
  invisible dans le log courant.

## v2.2.2 — 2026-07-19 (Bastien1307, Claude)

- **Cohérence des logs.** Le flux **cloud** est désormais préfixé « **Cloud :** »
  (connexion, découverte bâtiments/zones/étages, liste des unités, énergie,
  backoff, erreurs HTTP), à l'image des préfixes « Local : » / « Cache : » /
  « Icônes : ». On repère immédiatement la **source** de chaque ligne de log.

## v2.2.1 — 2026-07-19 (Bastien1307, Claude)

- **Clarté des logs.**
- Le **périmètre de recherche** MELCloud est désormais affiché **entre
  guillemets** (`"Devices"` / `"Areas"` / `"Floors"` — clés brutes de l'API,
  inchangées) au lieu d'être collé au texte. Voir `0 climatisation(s) dans
  "Floors"` est **normal** : les clims sont rangées dans `"Areas"` (les zones).
- Le log de rechargement du cache ne dit plus « **sans cloud** » (trompeur : il a
  lieu à **chaque** démarrage, avant le cloud) mais « **depuis le cache local
  (démarrage immédiat)** ». Le cloud se connecte juste après si internet est là
  et `Mode2 ≠ off`.
- **Typographie française** : espace avant « : » dans tous les logs (plugin.py +
  melcloud_local.py).

## v2.2.0 — 2026-07-19 (Bastien1307, Claude)

- **Intervalles local et cloud repensés.**
- **Local (`Refresh interval wifi (local)`)** : ajout du pas **5s** pour une
  interrogation locale ultra-réactive (valeurs autorisées : 5s, 10s, 20s, 30s
  *(défaut)*, 1m, 2m, 5m, ou `Off`).
- **Cloud (`Refresh interval web (cloud)`)** : **suppression des pas trop
  agressifs** (1s / 5s / 10s / 20s) qui déclenchaient le *throttle* MELCloud
  (blocage temporaire du compte). Le cloud commence désormais à **1 minute**,
  avec **5 min par défaut** (valeurs : 1m, 2m, 5m *(défaut)*, 10m, ou `Off`).
- **Nouvelle option « Off » sur le cloud** (comme le local en avait déjà une),
  avec un comportement important à comprendre :
  - Au **démarrage**, le cloud est utilisé **une seule fois** pour **découvrir
    les climatiseurs** (liste des unités + adresses MAC). Cette étape est
    indispensable : sans elle, une **première installation** ne pourrait jamais
    trouver les unités (le local a besoin des MAC pour cibler les adaptateurs).
  - **Une fois la découverte faite**, le cloud devient **totalement muet** :
    plus **aucune** requête cloud, **y compris l'énergie** (le rafraîchissement
    `ListDevices` toutes les 30 min est lui aussi coupé) et plus aucune tentative
    de reconnexion. Tout passe alors par le **local** et le **cache** persisté.
  - **Optimisation** : au démarrage, si le **cache contient déjà toutes les
    unités avec leur MAC**, la découverte cloud est **entièrement sautée** — le
    plugin est muet dès le démarrage, sans le moindre `login`/`ListDevices`. Le
    cloud n'est donc réellement sollicité qu'à la **première** installation
    (cache vide) ou après l'ajout d'une nouvelle clim. (Les compteurs kWh ne sont
    pas touchés sur ce chemin : le local les renseigne ensuite.)
- **Local ET cloud coupés** (`Mode1=off` + `Mode2=off`) : c'est accepté, mais un
  **avertissement clair** (`Domoticz.Error`) est logué au démarrage — après la
  découverte initiale des clims, plus **aucune** donnée n'est rafraîchie.

## v2.1.4 — 2026-07-19 (Bastien1307, Claude)

- **Logs entièrement en français**, de façon **fixe** (indépendante du paramètre
  `Language`). Toutes les lignes de log encore anglaises ou mixtes de `plugin.py`
  et `melcloud_local.py` sont traduites : connexion MELCloud, découverte des
  bâtiments / zones / étages, interrogation des unités, commandes envoyées
  (chaud, froid, ventilation, déshumidification, auto, extinction), consigne,
  rafraîchissement de l'énergie, erreurs HTTP, cycle de scan local, etc.
- Motivation : lors d'un dépannage avec un utilisateur d'une autre langue, quand
  je lui demande de chercher telle ligne de log, il doit voir **exactement le
  même texte** que moi.
- Les **noms de devices** (fonction `tr()`) ne changent pas : ils continuent de
  suivre la langue choisie dans le plugin. Seuls les logs sont concernés.
- Nettoyage complémentaire : **tous les commentaires de code** (allemand,
  anglais et accents français manquants) sont passés en français correct, et le
  dernier log encore anglais (résumé `Found N devices in building...` de
  `searchUnits`) a été traduit.

## v2.1.3 — 2026-07-19 (Bastien1307, Claude)

- Robustesse : si l'utilisateur supprime les devices d'une clim dans Domoticz
  (en gardant ceux des autres), ils sont désormais **recréés automatiquement**.
  Avant, la création était gardée par `len(Devices)==0` → les devices supprimés
  n'étaient jamais recréés et `onHeartbeat` plantait sur un `KeyError`. Création
  rendue idempotente (par unité) et garantie avant chaque synchronisation.
  (Remonté par harrykausl sur le forum.)

## v2.1.2 — 2026-07-19 (Bastien1307, Claude)

- Compatibilité pycryptodome : le paquet apt Debian/Raspberry Pi
  (`python3-pycryptodome`) expose le module sous `Cryptodome`, pas `Crypto` :
  `import Crypto` échouait alors que pycryptodome était installé — la couche
  locale se désactivait à tort et tout retombait sur le cloud. Un pont
  `Cryptodome` → `Crypto` est mis en place avant l'import de la lib vendorée, si
  bien que les deux méthodes d'installation (pip et apt) fonctionnent.
  (Remonté par harrykausl sur le forum.)

## v2.1.1 — 2026-07-18 (Bastien1307, Claude)

- Intervalle de rafraîchissement cloud (Mode2) robuste au champ vide/invalide :
  un champ vide ne plante plus `onStart` (`int('')` levait une exception), repli
  sur 120 s comme le fait déjà l'intervalle local (Mode1).

## v2.1.0 — 2026-07-15 (Bastien1307, Claude)

**Interface en français**
- Les devices et sélecteurs créés au démarrage sont **traduits en français**
  quand le paramètre `Language` vaut Français ; toute autre langue reste en
  anglais. Concerne les noms de devices (Mode, Ventilation, Consigne, Vanne
  horizontale/verticale, Temp. pièce, Infos unité, Verrou télécommande,
  Consommation, Groupe ext.) et les libellés des sélecteurs (modes, vitesses
  de ventilation, oscillation des vannes, niveaux du verrou).
- Le **formulaire de configuration** reste en anglais : ses libellés sont figés
  par Domoticz avant l'exécution du plugin, non traduisibles.
- Sans effet sur une installation existante (Domoticz ne renomme jamais un
  device déjà créé) ni sur la logique interne (dispatch par numéro d'unité).

## v2.0.0 — 2026-07-11 (Bastien1307, Claude)

**Contrôle LOCAL d'abord, cloud MELCloud en secours** — changement
d'architecture : le plugin n'est plus un client MELCloud, c'est un pilote LAN
qui garde le cloud en secours. Basé sur une campagne de tests réels des
adaptateurs MAC-577IF-2E (HTTP port 80).

- **Couche locale** (`melcloud_local.py` + lib [pymitsubishi](https://github.com/pymitsubishi/pymitsubishi)
  0.5.2 vendorée dans `pymitsubishi/`) : lecture d'état temps réel et commandes
  (power, mode, consigne, ventilation, vannes) directement sur le LAN.
- **Deux cadences distinctes** au choix : `Refresh interval wifi (local)`
  (10 s à 5 min, ou Off) et `Refresh interval web (cloud)` (secours).
- **Découverte réseau zéro-config** : IP trouvées par MAC (table ARP puis scan
  progressif du LAN ; sous-réseaux déduits des IP des autres matériels Domoticz
  via l'API locale → fonctionne aussi en **conteneur Docker bridge**).
  **Identité toujours vérifiée par la MAC** lue dans la réponse de la clim avant
  tout envoi ; IP révoquée et redécouverte si le DHCP redistribue.
- **Cache persisté** (`Domoticz.Configuration`) : unités + IP → **démarrage et
  fonctionnement 100 % local sans internet**.
- **Bascule automatique** : 3 échecs locaux consécutifs → poll/commandes via le
  cloud, retentatives locales périodiques (auto-guérison). Les protections
  anti-flapping ne s'appliquent plus qu'au chemin cloud (les données locales
  sont fiables → écriture directe, sans debounce).
- `requirements.txt` (`pycryptodome`, `requests`) + intégration
  `customstart.sh` pour les installs Docker. Sans pycryptodome : mode cloud-only
  propre avec message explicite.
- Le device témoin internet (Mode4) ne suspend plus que le chemin cloud.

**Température distante**
- Param `Remote temp` (`mac=idx,mac=idx`) : chaque clim régule sur un
  **thermomètre Domoticz de la pièce**, ré-injecté à chaque poll local. Vide =
  capteur interne (comportement historique).
- Arrondi de la valeur injectée au **pas de 0,5°** selon le mode : SUPÉRIEUR en
  froid/sec, INFÉRIEUR en chaud, au plus proche sinon (la clim ignore les
  dixièmes ; l'arrondi conservateur évite l'arrêt prématuré). Les multiples de
  0,5 exacts restent inchangés.

**Puissance**
- **Puissance instantanée réelle (W)** dans les compteurs kWh (le cloud
  renvoyait toujours 0 W) + somme par groupe extérieur.

**Verrou télécommande** — nouveau sélecteur par clim (Déverrouillé / Power /
Mode / Température / Tout), fonction locale non exposée par le cloud.
- À l'**arrêt du plugin** : les verrous actifs sont **levés physiquement** (sans
  toucher aux sélecteurs Domoticz) — personne ne reste bloqué télécommande en
  main si Domoticz est éteint.
- Au **démarrage** : si un sélecteur dit « verrouillé », le verrou est
  **ré-appliqué** dès que la clim répond en local.

**Icônes & interface**
- Icônes résolues **par nom** — plus aucun ID d'icône codé en dur. Base manquante
  → chargement automatique du zip embarqué `icons/<Base>.zip` ; base déjà en BDD
  (upload manuel historique) → reliée telle quelle, **sans doublon**. Repli icône
  standard si zip absent.
- 26 zips d'icônes embarqués dans `icons/` (constat : Domoticz ne lit qu'UNE
  icône par zip de plugin — un zip multi-icônes ne garde que la dernière ligne
  d'icons.txt).
- Détection **console au sol vs split mural par modèle** (`MFZ*` = console) pour
  les icônes de vane vertical — remplace le nom de pièce codé en dur.
- Les chaînes `if Level == …: image = …` de `onCommand` remplacées par des
  lookups dans les maps (source unique).
- `_update_if_changed` compare aussi l'icône : un device à valeur stable reçoit
  quand même sa nouvelle icône après un changement d'IDs.

**Divers**
- Nettoyage des logs répétitifs (poll local silencieux hors Debug). README
  réécrit + ces ReleaseNotes.

## v1.1.0 — 2026 (Bastien1307, ChatGPT) — sur la base schurgan v1.0.0

Correctifs et ajouts majeurs par rapport au dépôt d'origine
(https://github.com/schurgan/domoticz-python-melcloud) :

- **Consigne = vrai Thermostat** (Type 242/SetPoint, précision 0,5°) au lieu du
  Selector Switch d'origine à paliers de 1° (`16|17|…|31`) — réglage plus
  précis et interface adaptée.
- **Fin du flapping Marche/Arrêt** : validation de trame (rejet des snapshots
  cloud « zéro-és » physiquement impossibles) + anti-rebond sur le sélecteur
  Mode (confirmation sur 2 lectures) + dirty-check des écritures de devices.
- **Fin des crashes SIGABRT** : point unique de connexion avec garde
  anti-parallèle, `onConnect` idempotent, gardes de type sur toutes les
  réponses, purge des unités en double.
- **Compteurs d'énergie (kWh)** par clim (Unit 100+) et par **groupe extérieur**
  (Unit 150+, somme multi-split), rafraîchis périodiquement via ListDevices.
- Champ **GMT Offset supprimé** : conversion UTC→local automatique
  (`astimezone`, DST géré).
- **Device témoin internet** optionnel (Mode4) via l'API JSON locale.
- **Backoff API** sur erreurs HTTP répétées (500/429).

## v0.1 → v1.0.0 (gysmo38, schurgan, Dalonsic, ChatGPT)

Historique du plugin cloud d'origine : voir l'en-tête de `plugin.py` et
https://github.com/schurgan/domoticz-python-melcloud.
