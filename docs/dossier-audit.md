# Dossier d’audit du laboratoire

**État du dossier** — Les résultats ci-dessous proviennent du rapport fourni. Les essais de restitution ont été réalisés hors ligne. Le binôme confirme avoir réalisé les essais dans un laboratoire VirtualBox sur un réseau isolé. Le mode réseau exact et les systèmes d’exploitation des deux machines restent à documenter.

## 1. Périmètre et responsabilité

Le [rapport source](../samples/scan_exploits_exemple.json) est daté du 14 décembre 2026 à 14 h 51 min 47 s UTC. Il déclare deux cibles dans `scan_info.targets` et comporte deux hôtes. Le périmètre documentaire se limite aux deux équipements de cet exemple.

Pour les essais du projet, exclure tout autre équipement, notamment les réseaux de production, du campus et de tiers. Suspendre les essais en cas de doute sur le périmètre. Conserver les preuves originales en accès restreint et présenter des copies expurgées en soutenance.

| Pièce attendue | Éléments à vérifier | État |
|---|---|---|
| Accord du responsable | Responsable, opérateurs, opérations permises, période, contact d’arrêt | À fournir |
| Inventaire du laboratoire | Correspondance des deux équipements avec les actifs autorisés, OS et versions de référence | À confirmer |
| Environnement de test | VirtualBox et réseau de laboratoire isolé | Confirmés par le binôme |
| Illustration du réseau | Mode réseau VirtualBox et rattachement des deux machines | Capture datée à joindre pour illustrer la configuration |
| Résultats | Date, nombre d’hôtes, services et constats, empreinte du fichier | Disponibles ci-dessous |

L’[article 323-1 du Code pénal](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047052655) vise l’accès ou le maintien frauduleux dans un système informatique. La fiche de périmètre sert à matérialiser l’accord du responsable du laboratoire.

## 2. Architecture logicielle et flux de données

Le schéma représente les dépendances logicielles. La topologie physique reste à documenter avec les pièces du laboratoire.

```mermaid
flowchart TD
    A["Inventaire du laboratoire"] --> B["Observations de services"]
    C["NVD et CVSS"] --> D["Association aux CVE"]
    B --> D
    D --> E["Priorités du projet"]
    F["FIRST EPSS et CISA KEV"] --> E
    E --> G["Rapport JSON enrichi"]
    H["Références publiques"] --> G
    G --> I["Synthèse HTML et PDF"]
    G --> J["Comparaison des audits"]
    K["Rapport antérieur"] --> J
    G --> L["Tableau de bord local"]
    L <--> M[("SQLite")]
    L --> N["Décisions et justificatifs"]
```

| Responsabilité | Développement du projet | Composants réutilisés |
|---|---|---|
| Coordination et restitution des observations | audit.py, scanner.py | Python, Nmap et python-nmap |
| Qualification des résultats | enrichment.py, prioritize.py, exploits.py | NVD, FIRST, CISA, Exploit-DB et SearchSploit |
| Comparaison et rapport | diff.py, reporter.py, modèle HTML | Jinja2 et WeasyPrint |
| Suivi des corrections | suivi-vulnerabilites, interface et historique | SQLite et navigateur |

Le tableau de bord lit les rapports déjà produits. Les décisions restent locales dans SQLite. Le rapport technique ne lit pas cette base et ne peut donc pas certifier les corrections.

## 3. Interprétation et arbitrages

Un nom de service ou une version déclarée peut être incomplet, ambigu ou différent du paquet réellement installé. Certains éditeurs rétroportent des correctifs sans modifier la version principale. Une association à une CVE reste une hypothèse tant que l’inventaire et l’avis de l’éditeur ne confirment pas son applicabilité.

La [gravité CVSS](https://www.first.org/cvss/) décrit les conséquences techniques. [EPSS](https://www.first.org/epss/) estime la probabilité d’exploitation observée dans les 30 prochains jours. [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) indique une exploitation connue dans le monde réel. Aucun de ces éléments ne prouve un incident local.

| Ordre de décision | Règle appliquée dans prioritize.py | Justification |
|---|---|---|
| Urgent | Présence dans KEV | Examiner en premier les cas pour lesquels une exploitation a été documentée. |
| Élevée | Sinon, CVSS ≥ 9 ou EPSS ≥ 50 % | Ne pas masquer une gravité critique par une probabilité faible, ou inversement. |
| Moyenne | Sinon, CVSS ≥ 7 ou EPSS ≥ 10 % | Conserver une file de revue intermédiaire. |
| Faible | Autres cas | Revoir les données manquantes avant de reporter une action. |

Ces seuils sont des choix du projet. Ils ne constituent ni des délais contractuels ni une mesure calibrée du risque métier. Une priorité absente du rapport est affichée « À qualifier ». Une valeur manquante déjà convertie en zéro en amont ne peut plus être distinguée d’un vrai zéro dans la synthèse.

## 4. Résultats vérifiables et décision

| Indicateur du rapport fourni | Valeur |
|---|---:|
| Hôtes / entrées de services | 2 / 43 |
| Occurrences / identifiants CVE distincts | 292 / 203 |
| Urgentes / élevées / moyennes / faibles | 4 / 65 / 120 / 103 |
| Occurrences avec référence publique / CVE distinctes concernées | 99 / 64 |

Une CVE présente sur plusieurs services compte plusieurs fois dans la charge de traitement. Les 99 occurrences référencées ne représentent ni 99 exploits distincts ni 99 compromissions. Le recensement est non exhaustif et dépend de la couverture, de la disponibilité et de la date des sources. Une liste vide ne permet pas de trancher entre absence de référence et information indisponible.

**Décision proposée** — Faire examiner les quatre occurrences urgentes par les responsables des actifs. Pour chaque décision, noter le responsable, la justification, l’échéance et la preuve de vérification. Examiner ensuite les 65 occurrences élevées. Un constat absent au contrôle suivant reste non observé jusqu’à validation indépendante.

## 5. Protocole de validation et preuves

Empreinte SHA-256 du rapport de référence daté du 14 décembre 2026
`a46cb5db90aba2d00d826ab7ca02e8380949692cd65ab3188b0f60bce8115432`

Depuis la racine du dépôt, avec les dépendances du projet, reproduire uniquement les contrôles hors ligne.

```sh
python3 -m unittest discover -s tests -p 'test_report_summary.py' -v
python3 -m unittest discover -s tests -p 'test_diff.py' -v
(cd suivi-vulnerabilites && python3 -m unittest -v && node test_history.js)
```

| Contrôle | Critère d’acceptation | Trace |
|---|---|---|
| Décompte | Totaux et références conformes au tableau, sans confondre occurrences et CVE | [Tests du rapport](../tests/test_report_summary.py) |
| Données incomplètes | Priorité à qualifier, EPSS indisponible, avertissement si rapport vide | Tests du rapport |
| Disparition d’un hôte | Aucune correction déduite automatiquement | [Tests différentiels](../tests/test_diff.py) |
| Historique | Import répété sans doublon et conservation des décisions après réouverture | [Tests SQLite](../suivi-vulnerabilites/test_app.py) |
| Simulation | Six observations fictives, 219 persistantes et 73 non observées entre les extrêmes | [Test de comparaison](../suivi-vulnerabilites/test_history.js) |
| PDF | Génération d’un fichier PDF, puis contrôle visuel des sauts de page, tableaux et accents | Contrôle visuel à consigner séparément |

Les tests de restitution ne mesurent pas la précision des associations. Pour l’évaluer, rapprocher une sélection documentée de constats des versions effectivement installées et des bulletins éditeurs. Consigner séparément les cas confirmés, rejetés et indéterminés. Aucune mesure de précision ou de rappel n’est revendiquée sans référence indépendante.

[Protocole de validation et interprétation des indicateurs](protocole-validation.md)
