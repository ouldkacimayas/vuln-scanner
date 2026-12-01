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

- **scanner.py** — lance nmap sur les cibles, récupère les ports, services et
  versions, et produit un JSON.
- **enrichment.py** — pour chaque service, interroge l'API du NVD (NIST) pour
  trouver les CVE associées, avec leur score CVSS et leur gravité.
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
├── samples/              # exemples de sorties
└── reports/              # sorties générées (non versionnées)
```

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

Un rapport généré sur une machine [Metasploitable 2](https://docs.rapid7.com/metasploit/metasploitable-2/)
est disponible dans `samples/report_example.pdf`.

## Limites connues

L'enrichissement utilise la **recherche par mots-clés** du NVD
(`produit + version`). Cette méthode est simple mais imparfaite :

- **Faux positifs** : certaines CVE remontées mentionnent le mot-clé mais
  concernent un autre produit.
- **Faux négatifs** : des versions non écrites telles quelles dans les
  descriptions du NVD peuvent ne rien remonter.

## Améliorations prévues

- **v0.2.0 — matching par CPE** : remplacer la recherche par mots-clés par des
  identifiants normalisés `cpe:2.3:a:vendor:product:version` pour une
  corrélation CVE précise, sans faux positifs.
- Dockerisation de l'outil.
- Priorisation par exploitabilité (présence d'un exploit public connu).

## Auteurs

- Mayas OULD KACI
- [Nom du binôme]