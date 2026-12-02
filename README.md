# Scanner de vulnérabilités automatisé

Outil en ligne de commande qui scanne un réseau, identifie les services et
leurs versions, les croise avec les vulnérabilités connues (CVE) via la base
du NVD, puis génère un rapport d'audit lisible en HTML et PDF.

Projet réalisé en binôme dans le cadre du Master 2 Cybersécurité
(Université de Caen Normandie / ENSICAEN).

> ⚠ **Usage légal uniquement.** Cet outil ne doit être utilisé que sur des
> machines et réseaux dont vous avez le contrôle (environnement de test isolé).
> Scanner un système sans autorisation est illégal (art. 323 du Code pénal).

## Fonctionnement

Le projet suit une chaîne en trois étapes, reliées par un fichier JSON :

```
config.yaml → [ scanner.py ] → scan_result.json
                                      ↓
                              [ enrichment.py ]  (API NVD)
                                      ↓
                              scan_enriched.json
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
- **reporter.py** — transforme le JSON enrichi en un rapport d'audit HTML/PDF,
  avec les vulnérabilités triées par gravité.

## Arborescence

```
vuln-scanner/
├── scanner.py
├── enrichment.py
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
- Un accès Internet pour l'étape d'enrichissement (API NVD)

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
python3 scanner.py        # scan réseau      -> reports/scan_result.json
python3 enrichment.py     # enrichissement   -> reports/scan_enriched.json
python3 reporter.py       # rapport          -> reports/report.html et .pdf
```

> L'enrichissement est volontairement lent (6 s entre chaque requête) pour
> respecter la limite du NVD sans clé API (5 requêtes / 30 s). Une clé API
> gratuite (renseignée dans `enrichment.py`) accélère fortement le traitement.

## Exemple de rapport

Un rapport généré sur un lab de test
([Metasploitable 2](https://docs.rapid7.com/metasploit/metasploitable-2/) et
une VM Windows volontairement vulnérable) est disponible dans
`samples/report_example.pdf`.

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

## Améliorations envisagées

- Résolution CPE plus fine (API CPE du NVD) pour les services sans CPE
  d'application.
- Dockerisation de l'outil.
- Priorisation par exploitabilité (présence d'un exploit public connu).

## Auteurs

- Mayas OULD KACI
- Nadya BOUSSAID