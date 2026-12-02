# Scanner de vulnérabilités automatisé

Outil en ligne de commande qui scanne un réseau, identifie les services et
leurs versions, les croise avec les vulnérabilités connues (CVE) via la base
du NVD, les **priorise** (gravité CVSS, probabilité EPSS, exploitation avérée
CISA KEV), puis génère un rapport d'audit lisible en HTML et PDF.

Projet réalisé en binôme dans le cadre du Master 2 Cybersécurité
(Université de Caen Normandie / ENSICAEN).

> ⚠ **Usage légal uniquement.** Cet outil ne doit être utilisé que sur des
> machines et réseaux dont vous avez le contrôle (environnement de test isolé).
> Scanner un système sans autorisation est illégal (art. 323 du Code pénal).

## Fonctionnement

Le projet suit une chaîne en quatre étapes, reliées par un fichier JSON :

```
config.yaml → [ scanner.py ] → scan_result.json
                                      ↓
                              [ enrichment.py ]  (API NVD)
                                      ↓
                              scan_enriched.json
                                      ↓
                              [ prioritize.py ]  (CISA KEV + EPSS)
                                      ↓
                              scan_prioritized.json
                                      ↓
                              [ reporter.py ] → report.html / report.pdf
```

- **scanner.py** — lance nmap sur les cibles, récupère les ports, services,
  versions et l'identifiant CPE détecté par nmap, et produit un JSON.
- **enrichment.py** — pour chaque service, interroge l'API du NVD (NIST). Il
  utilise en priorité l'identifiant normalisé **CPE** (correspondance précise
  produit + plage de versions), et retombe sur une recherche par mots-clés
  lorsqu'aucun CPE d'application n'est disponible. Chaque CVE est récupérée
  avec son score CVSS et sa gravité.
- **prioritize.py** — croise chaque CVE avec le catalogue **CISA KEV**
  (vulnérabilités activement exploitées) et le score **EPSS** (probabilité
  d'exploitation), puis calcule un niveau de priorité
  (Urgent / Élevée / Moyenne / Faible).
- **reporter.py** — transforme le JSON priorisé en un rapport d'audit HTML/PDF :
  vulnérabilités triées par priorité, score EPSS, et mise en avant des CVE
  activement exploitées.

## Arborescence

```
vuln-scanner/
├── scanner.py
├── enrichment.py
├── prioritize.py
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
- **nmap** installé sur la machine (`sudo apt install nmap`)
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

2. **Lancer la chaîne complète** :

```bash
python3 scanner.py        # scan réseau       -> reports/scan_result.json
python3 enrichment.py     # enrichissement    -> reports/scan_enriched.json
python3 prioritize.py     # priorisation      -> reports/scan_prioritized.json
python3 reporter.py       # rapport           -> reports/report.html et .pdf
```

> L'enrichissement est volontairement lent (6 s entre chaque requête) pour
> respecter la limite du NVD sans clé API (5 requêtes / 30 s). Une clé API
> gratuite (renseignée dans `enrichment.py`) accélère fortement le traitement.
> La priorisation, elle, est rapide : le catalogue KEV est téléchargé une fois
> et les scores EPSS sont récupérés par lots.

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

## Limites connues

- Les services pour lesquels nmap ne fournit pas de CPE d'application retombent
  sur la recherche par mots-clés, qui peut laisser quelques faux positifs
  résiduels.
- Les versions exprimées en plage par nmap (ex. « 3.X - 4.X ») ne sont pas
  utilisées pour filtrer : la recherche porte alors sur le produit entier.
- Seuls les CPE d'**application** (type `a`) sont exploités. Les CPE de
  **système** (`o`) sont volontairement ignorés, car les utiliser ferait
  remonter toute CVE affectant l'OS (faux positifs massifs).

## Historique des versions

- **v0.1.0** — chaîne complète : scan nmap, enrichissement CVE par mots-clés,
  rapport HTML/PDF.
- **v0.2.0** — enrichissement par identifiant **CPE** (correspondance produit +
  plage de versions via le NVD) : supprime les faux positifs croisés de la
  recherche par mots-clés et comble les versions auparavant manquées.
- **v0.3.0** — correctif : le matching CPE est limité aux **applications**
  (`a`). Les CPE de **système** (`o`), qui faisaient remonter toute CVE
  affectant l'OS, sont écartés au profit du repli par mots-clés.
- **v0.4.0** — **priorisation avancée** : croisement CVSS × EPSS (FIRST) ×
  CISA KEV, niveau de priorité par CVE, et mise en avant des vulnérabilités
  activement exploitées dans le rapport.

## Améliorations envisagées

- Résolution CPE plus fine (API CPE du NVD) pour les services sans CPE
  d'application.
- Tests unitaires (pytest) et intégration continue (GitHub Actions).
- Mode différentiel (comparer deux scans pour voir les CVE nouvelles/corrigées).
- Dockerisation de l'outil.

## Auteurs

- Mayas OULD KACI
- Nadya BOUSSAID