# Scanner de vulnérabilités automatisé

Outil en ligne de commande qui scanne un réseau, identifie les services et
leurs versions, les croise avec les vulnérabilités connues (CVE) via la base
du NVD, les **priorise** (gravité CVSS, probabilité EPSS, exploitation avérée
CISA KEV), recense les **exploits publics** associés (Exploit-DB), puis génère
un rapport d'audit lisible en HTML et PDF.

Projet réalisé en binôme dans le cadre du Master 2 Cybersécurité
(Université de Caen Normandie / ENSICAEN).

> ⚠ **Usage légal uniquement.** Cet outil ne doit être utilisé que sur des
> machines et réseaux dont vous avez le contrôle (environnement de test isolé).
> Scanner un système sans autorisation est illégal (art. 323 du Code pénal).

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
  vulnérabilités triées par priorité, score EPSS, CVE activement exploitées et
  exploits publics associés.

## Arborescence

```
vuln-scanner/
├── scanner.py
├── enrichment.py
├── prioritize.py
├── exploits.py
├── reporter.py
├── config.yaml
├── requirements.txt
├── templates/
│   └── report_template.html
└── samples/              # exemples de sorties
```

> Le dossier `reports/` (sorties générées) est créé à l'exécution et n'est pas
> versionné (voir `.gitignore`).

## Prérequis

- Python 3
- **nmap** installé (`sudo apt install nmap`)
- **searchsploit** / Exploit-DB installé (`sudo apt install exploitdb`, déjà
  présent sur Kali ; à mettre à jour avec `searchsploit -u`)
- Un accès Internet pour l'enrichissement (API NVD) et la priorisation
  (CISA KEV, EPSS)

## Installation

```bash
git clone https://github.com/ouldkacimayas/vuln-scanner.git
cd vuln-scanner
pip install -r requirements.txt
```

> Sur Debian/Kali, WeasyPrint peut nécessiter quelques bibliothèques système :
> `sudo apt install libpango-1.0-0 libpangocairo-1.0-0`

## Utilisation

1. **Configurer les cibles** dans `config.yaml` :

```yaml
targets:
  - 192.168.56.110      # IP de la machine cible (lab isolé)
scan_options: "-sV -T4"
output: reports/scan_result.json
```

2. **Lancer la chaîne** :

```bash
python3 scanner.py        # scan réseau       -> reports/scan_result.json
python3 enrichment.py     # enrichissement    -> reports/scan_enriched.json
python3 prioritize.py     # priorisation      -> reports/scan_prioritized.json
python3 exploits.py       # exploits publics  -> reports/scan_exploits.json
python3 reporter.py       # rapport           -> reports/report.html et .pdf
```

> L'enrichissement est volontairement lent (6 s entre chaque requête) pour
> respecter la limite du NVD sans clé API (5 requêtes / 30 s). Une clé API
> gratuite (renseignée dans `enrichment.py`) accélère fortement le traitement.
> La priorisation et la recherche d'exploits sont rapides (KEV téléchargé une
> fois, EPSS par lots, searchsploit en local).

## Exemple de rapport

Un rapport généré sur un lab de test
([Metasploitable 2](https://docs.rapid7.com/metasploit/metasploitable-2/) et
une VM Windows volontairement vulnérable) est disponible dans
`samples/report_example.pdf`.

## Priorisation

Le niveau de priorité croise trois signaux complémentaires :

- **CVSS** — la gravité technique de la vulnérabilité.
- **EPSS** (FIRST) — la probabilité qu'elle soit exploitée.
- **CISA KEV** — le fait qu'elle soit *déjà* exploitée dans la nature.

| Priorité | Condition |
| --- | --- |
| **Urgent** | présente dans le catalogue CISA KEV |
| **Élevée** | CVSS ≥ 9 ou EPSS ≥ 0.5 |
| **Moyenne** | CVSS ≥ 7 ou EPSS ≥ 0.1 |
| **Faible** | le reste |

La disponibilité d'un **exploit public** (Exploit-DB) est indiquée en plus,
comme signal d'exploitabilité concret.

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

## Améliorations envisagées

- Résolution CPE plus fine (API CPE du NVD) et meilleure normalisation des
  versions.
- Tests unitaires (pytest) et intégration continue (GitHub Actions).
- Mode différentiel (comparer deux scans).
- Dockerisation de l'outil.

## Auteurs

- Mayas OULD KACI
- Nadya BOUSSAID