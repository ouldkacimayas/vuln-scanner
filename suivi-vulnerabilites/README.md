# Suivi des vulnérabilités
Sur Mac, double-cliquer sur Lancer.command ou lancer python3 app.py dans ce dossier. Python 3.9+ sans dépendance. Utiliser l’adresse locale affichée et garder le Terminal ouvert. Arrêter avec Ctrl+C.

## Installation dans le projet
Placer le dossier suivi-vulnerabilites à la racine du projet vuln-scanner-main, à côté de reports. Au démarrage, le tableau importe reports/scan_exploits.json s’il existe. L’import manuel reste disponible pour tout rapport compatible. Aucun scan déclenché. Pour conserver les actions de la V2, arrêter la V2 et copier suivi.sqlite dans suivi-vulnerabilites avant le premier démarrage. La première ouverture d’une base existante crée sauvegarde.sqlite. Ne jamais publier ces fichiers ni les audits confidentiels.
Sans rapport ni base, l’exemple du 14 décembre 2026 est chargé. Son étiquette repose sur sa date. Un ancien audit simulé importé manuellement dans la V2 peut rester dans la base copiée.

## Présentation
Ouvrir Voir la démo, puis Historique. Les six audits simulés utilisent des sous-ensembles de l’exemple. Ils restent en mémoire, en lecture seule. La comparaison initiale porte sur six observations hebdomadaires. Cliquer sur un groupe pour voir ses lignes, sur une légende pour masquer une courbe et sur une ligne de dates pour comparer avec l’audit précédent. L’axe horizontal espace les audits uniformément. La synthèse PDF passe par Imprimer puis Enregistrer au format PDF. Elle inclut les indicateurs de l’audit choisi et la série complète.
Les statuts actuels sont communs aux audits pour une même IP, un même port, protocole et identifiant CVE. Les volumes historiques décrivent les observations, pas les corrections. Vérifier la stabilité du périmètre et les réattributions IP. Stockage local non chiffré, usage individuel et fichiers de confiance.
Tests facultatifs : python3 -m unittest et node test_history.js.

## Validation et qualité
Voir le [protocole de revue documentaire](../docs/protocole-validation.md). Les annotations restent locales. Le CSV exporté contient des informations potentiellement sensibles.

## Recommandations et clôture
Dans **Constats → Gérer**, la fiche reprend le texte fourni par le rapport ou propose un plan général à confirmer. Six familles disposent de liens vers les portails éditeurs (Apache HTTP Server, PostgreSQL, MySQL, Microsoft, OpenSSH et Samba). Le lien dépend du nom du produit. Il ne garantit pas l’applicabilité d’un bulletin. Pour les anciens audits, réimporter le JSON complet afin de récupérer le produit.

**Ajouter au plan d’action** conserve les notes existantes. Renseigner la référence retenue et, le cas échéant, la mesure temporaire. Pour passer à **Correction validée**, indiquer la référence d’une preuve contrôlée par le responsable. L’outil vérifie la présence de texte, pas le contenu du justificatif. Les actions sont partagées entre les audits pour une même clé. Ne pas saisir de secrets.

Test des correspondances avec Node.js via `node test_remediation.js`.

## Faux positifs et performance

Dans **Constats → Gérer → Faux positif**, saisir une source et un motif. Les anciennes fiches incomplètes apparaissent dans le compteur « à documenter ». Le changement de statut conserve la décision dans l’historique. Cette décision opérationnelle est distincte du verdict de la revue documentaire par audit.

**Performance** décrit les statuts actuels des clés de l’audit sélectionné, même si les actions ont évolué depuis. Les clés communes sont suivies sur tout l’historique disponible. Utiliser des bases séparées pour les essais et la production afin de ne pas mélanger les premières observations.

- MTTR en jours de 24 h, de la première observation conservée au début de la dernière séquence continue de validation des dossiers actuellement corrigés. Une modification de note ne déplace pas cette date. Après réouverture, la durée inclut les épisodes antérieurs.
- Respect des échéances parmi les corrections validées ayant une date limite lors de la validation, jour limite inclus dans le fuseau du navigateur. Les retards ouverts sont comptés séparément. Aucun engagement contractuel n’est déduit.
- Âge moyen et maximum des dossiers ouverts depuis la première observation. Dates de départ absentes ou futures exclues. N/D indique un dénominateur nul.
- Réouverture si un statut ouvert a suivi une validation au moins une fois. Chaque clé compte une seule fois. La disparition d’un constat ne modifie aucun statut.

Tests complémentaires avec `node test_performance.js`.
