# Scanner de vulnérabilités automatisé

![CI](https://github.com/ouldkacimayas/vuln-scanner/actions/workflows/ci.yml/badge.svg)

Outil en ligne de commande qui scanne un réseau, identifie les services et
leurs versions, les croise avec les vulnérabilités connues (CVE) via la base
du NVD, les **priorise** (gravité CVSS, probabilité EPSS, exploitation avérée
CISA KEV), recense les **exploits publics** associés (Exploit-DB), puis génère
un rapport d'audit lisible en HTML et PDF (avec graphiques de répartition).
Un **mode différentiel** permet de comparer deux scans dans le temps.

Projet réalisé en binôme dans le cadre du Master 2 Cybersécurité
(Université de Caen Normandie / ENSICAEN).

> ⚠ **Usage légal uniquement.** Cet outil ne doit être utilisé que sur des
> machines et réseaux dont vous avez le contrôle (environnement de test isolé).
> Limiter les essais au périmètre explicitement autorisé par le responsable du laboratoire.

**Laboratoire de test** — Le binôme a utilisé VirtualBox et isolé le réseau de test. Le rapport d’exemple porte sur deux machines du laboratoire.

[Architecture, périmètre, critères de priorité et preuves de validation](docs/dossier-audit.md)
 · [Tableau de bord et suivi des corrections](suivi-vulnerabilites/README.md)

## Fonctionnement

Le projet suit une chaîne de cinq étapes, reliées par un fichier JSON :

```
config.yaml → [ scanner.py ] → scan_result.json
                                      ↓
                              [ enrichment.py ]  (API NVD — CPE + mot-clé)
                                      ↓
                              scan_enriched.json
                                      ↓
                              [ prioritize.py ]  (CISA KEV + EPSS)
                                      ↓
                              scan_prioritized.json
                                      ↓
                              [ exploits.py ]    (Exploit-DB / searchsploit)
                                      ↓
                              scan_exploits.json
                                      ↓
                              [ reporter.py ] → report.html / report.pdf
```

- **scanner.py** — lance nmap sur les cibles, récupère les ports, services,
  versions et l'identifiant CPE détecté par nmap.
- **enrichment.py** — pour chaque service, interroge l'API du NVD. Il utilise
  en priorité l'identifiant **CPE** (correspondance produit + plage de
  versions) et retombe sur une recherche par **mots-clés** quand le CPE n'est
  pas disponible ou ne renvoie aucun résultat.
- **prioritize.py** — croise chaque CVE avec le catalogue **CISA KEV**
  (vulnérabilités activement exploitées) et le score **EPSS** (probabilité
  d'exploitation), puis calcule un niveau de priorité
  (Urgent / Élevée / Moyenne / Faible).
- **exploits.py** — pour chaque CVE, recherche un **exploit public** via
  `searchsploit` (Exploit-DB) et ajoute titre, EDB-ID et lien.
- **reporter.py** — transforme le JSON final en rapport d'audit HTML/PDF :
  synthèse, graphiques de répartition (priorité et gravité), vulnérabilités
  triées par priorité, score EPSS, CVE activement exploitées et exploits
  publics associés.

Deux outils complètent la chaîne :

- **audit.py** — orchestrateur : exécute toute la chaîne en une seule commande,
  et s'arrête proprement si une étape échoue.
- **diff.py** — mode différentiel : compare deux rapports (deux scans à des
  dates différentes) et liste les CVE **apparues**, **non observées** et les
  changements de services observés.

## Arborescence

```
vuln-scanner/
├── scanner.py
├── enrichment.py
├── prioritize.py
├── exploits.py
├── reporter.py
├── diff.py                 # mode différentiel
├── audit.py                # orchestrateur (chaîne complète)
├── config.yaml
├── requirements.txt
├── conftest.py             # configuration des tests
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── templates/
│   └── report_template.html
├── tests/                  # tests unitaires (pytest)
│   ├── test_enrichment.py
│   ├── test_prioritize.py
│   └── test_exploits.py
├── .github/
│   └── workflows/
│       └── ci.yml          # intégration continue (GitHub Actions)
└── samples/                # exemples de sorties
```

> Le dossier `reports/` (sorties générées) est créé à l'exécution et n'est pas
> versionné (voir `.gitignore`).

## Installation

Deux options au choix : **installation native** ou **Docker**.

### Option A — Installation native

Dépendances système (Debian / Kali) :

```bash
sudo apt install -y nmap exploitdb \
  libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 \
  libgdk-pixbuf-2.0-0 libffi-dev fonts-dejavu-core
```

- `nmap` — le scan réseau
- `exploitdb` — fournit `searchsploit` (déjà présent sur Kali ; à mettre à jour
  avec `searchsploit -u`)
- les bibliothèques `lib*` — dépendances natives de WeasyPrint (génération PDF)

Dépendances Python (idéalement dans un environnement virtuel) :

```bash
git clone https://github.com/ouldkacimayas/vuln-scanner.git
cd vuln-scanner
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Un accès Internet est nécessaire pour l'enrichissement (API NVD) et la
priorisation (CISA KEV, EPSS).

### Option B — Docker

Tout l'environnement (nmap, searchsploit, WeasyPrint, dépendances Python) est
embarqué dans l'image. Aucune installation manuelle n'est requise.

```bash
docker compose build
docker compose run --rm scanner
```

Options utiles (transmises à `audit.py`) :

```bash
docker compose run --rm scanner -k VOTRE_CLE_NVD
docker compose run --rm scanner --diff reports/ancien_scan.json
```

> `docker-compose.yml` active `network_mode: host` (pour atteindre le réseau de
> test) et monte le dossier `reports/` afin que les rapports générés dans le
> conteneur soient accessibles sur la machine hôte.

## Utilisation

1. **Configurer les cibles** dans `config.yaml` :

```yaml
targets:
  - 192.168.56.111      # IP de la machine cible (lab isolé)
scan_options: "-sV -T4"
output: reports/scan_result.json
```

2. **Lancer la chaîne complète** en une commande :

```bash
python3 audit.py                 # chaîne complète
python3 audit.py -k VOTRE_CLE    # avec clé API NVD (enrichissement accéléré)
```

Ou étape par étape :

```bash
python3 scanner.py        # scan réseau       -> reports/scan_result.json
python3 enrichment.py     # enrichissement    -> reports/scan_enriched.json
python3 prioritize.py     # priorisation      -> reports/scan_prioritized.json
python3 exploits.py       # exploits publics  -> reports/scan_exploits.json
python3 reporter.py       # rapport           -> reports/report.html et .pdf
```

> L'enrichissement est volontairement lent (6 s entre chaque requête) pour
> respecter la limite du NVD sans clé API (5 requêtes / 30 s). Une clé API
> gratuite accélère fortement le traitement. La priorisation et la recherche
> d'exploits sont rapides (KEV téléchargé une fois, EPSS par lots, searchsploit
> en local).

## Mode différentiel

`diff.py` compare deux rapports enrichis (sorties de `prioritize.py` ou
`exploits.py`) produits à deux dates différentes :

```bash
python3 diff.py reports/ancien_scan.json reports/scan_exploits.json
```

Le fichier `scan_diff.json` distingue les constats nouveaux, persistants et
**non observés**. Une machine indisponible, un changement de périmètre ou un
rapport incomplet peuvent expliquer une absence. Une correction doit être
validée séparément avant de clôturer le constat.

Dans le JSON, `not_observed_cves` remplace `fixed_cves` à la racine (liste)
et dans `summary` (nombre). Le champ historique `closed_services` désigne
les services absents du nouveau rapport, sans preuve de fermeture.

Il peut aussi être enchaîné directement après la chaîne :

```bash
python3 audit.py --diff reports/ancien_scan.json
```

## Priorisation

Le niveau de priorité croise trois signaux complémentaires :

- **CVSS** — la gravité technique de la vulnérabilité.
- **EPSS** (FIRST) — la probabilité qu'elle soit exploitée.
- **CISA KEV** — le fait qu'elle soit *déjà* exploitée.

| Priorité | Condition |
| --- | --- |
| **Urgent** | présente dans le catalogue CISA KEV |
| **Élevée** | CVSS ≥ 9 ou EPSS ≥ 0.5 |
| **Moyenne** | CVSS ≥ 7 ou EPSS ≥ 0.1 |
| **Faible** | le reste |

La disponibilité d'un **exploit public** (Exploit-DB) est indiquée en plus,
comme signal d'exploitabilité concret.

## Tests et intégration continue

Les fonctions critiques (enrichissement, priorisation, exploits) sont couvertes
par des tests unitaires (`pytest`) :

```bash
python3 -m pytest -v
```

À chaque *push* sur GitHub, une **intégration continue** (GitHub Actions,
`.github/workflows/ci.yml`) installe les dépendances, lance `flake8` (erreurs de
syntaxe) puis la suite de tests, sur Python 3.11.

## Limites connues

- Seuls les CPE d'**application** (type `a`) sont exploités. Les CPE de
  **système** (`o`) sont ignorés, car ils feraient remonter toute CVE affectant
  l'OS (faux positifs massifs) ; ces services passent par le mot-clé.
- Quand la recherche CPE ne renvoie rien, le repli par mots-clés peut laisser
  quelques faux positifs résiduels.
- Les versions comportant un suffixe de distribution (ex. « 4.7p1 Debian
  8ubuntu1 ») ou exprimées en plage (ex. « 3.X - 4.X ») ne matchent pas
  toujours : certains services peuvent rester sans CVE.
- La liste des exploits (Exploit-DB) est fournie à titre indicatif et de façon
  non exhaustive.
- **Mode différentiel** : un service qui disparaît entre deux scans est compté
  comme « corrigé », mais cela peut aussi venir d'un service non interrogé ce
  jour-là (timeout, machine éteinte) ou d'un **port éphémère** réattribué
  (ex. Java RMI) — ce n'est pas toujours une vraie remédiation. Les résultats
  d'enrichissement peuvent aussi légèrement varier d'un run à l'autre.

## Historique des versions

- **v0.1.0** — chaîne complète : scan nmap, enrichissement CVE par mots-clés,
  rapport HTML/PDF.
- **v0.2.0** — enrichissement par identifiant **CPE** (correspondance produit +
  plage de versions via le NVD).
- **v0.3.0** — matching CPE limité aux **applications** (`a`) ; les CPE de
  **système** (`o`) sont écartés au profit du repli par mots-clés.
- **v0.4.0** — **priorisation avancée** : croisement CVSS × EPSS (FIRST) ×
  CISA KEV, niveau de priorité par CVE.
- **v0.5.0** — recensement des **exploits publics** (Exploit-DB / searchsploit)
  et repli mot-clé quand le CPE ne renvoie rien.
- **v0.6.0** — **outillage et industrialisation** : graphiques de répartition
  dans le rapport, mode différentiel (`diff.py`), orchestrateur (`audit.py`),
  tests unitaires + intégration continue, dockerisation (Dockerfile +
  docker-compose).

## Améliorations envisagées

- Conseils de remédiation par CVE (rapport actionnable).
- Résolution CPE plus fine (API CPE du NVD) et meilleure normalisation des
  versions.
- Journalisation (module `logging`) et profils de scan configurables.

## Auteurs

- Mayas OULD KACI
- Nadya BOUSSAID