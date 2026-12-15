# Évaluation documentaire des constats

Dans **Validation et qualité**, sélectionner la date du rapport et exporter la grille initiale. Conserver cette version avec l’empreinte du rapport source. Le bouton « Voir un exemple fictif » présente une série pédagogique autonome en lecture seule. Quitter la démo avant toute annotation.

## Unité et sélection
Un constat associe une IP, un port, un protocole et un identifiant CVE dans un rapport. Une même CVE peut concerner plusieurs constats. Le module ordonne les clés par empreinte SHA-256 avec le préfixe fixe `revue-1:`. Il retient jusqu’à 4 urgents, 10 élevés, 10 moyens et 6 faibles. Les places vacantes sont complétées dans l’ordre des empreintes, toutes priorités confondues, jusqu’à 30 ou épuisement. Les chiffres décrivent la sélection, sans extrapolation. L’échantillon surreprésente les urgences.

## Règles d’annotation
1. Faire examiner les documents de référence indépendamment du score de priorité. Utiliser l’inventaire daté, les avis éditeurs et les justificatifs de maintenance disponibles.
2. Choisir **Confirmé** si les pièces démontrent l’applicabilité à la date du rapport, **Faux positif** si elles l’excluent, **Indéterminé** si elles sont insuffisantes ou contradictoires. Une correction postérieure ne change pas le verdict initial.
3. Inscrire une référence documentaire et une justification. En cas de doute, nommer la pièce manquante. Faire relire les cas contestés par le second membre du binôme. Ne saisir aucun secret.
4. Exporter le CSV après revue. Seul le dernier verdict par constat compte. L’historique reste dans SQLite, distinct du suivi des actions. Les rapports de même date et de mêmes clés partagent la revue. Conserver les exports en accès restreint.

## Indicateurs
Pour C confirmés, F faux positifs, I indéterminés et N constats du rapport, les formules sont les suivantes.

| Mesure | Calcul |
|---|---|
| Précision sur les verdicts tranchés | C / (C + F) |
| Proportion de fausses découvertes | F / (C + F) |
| Indéterminés parmi les cas examinés | I / (C + F + I) |
| Couverture du rapport | (C + F + I) / N |

Un dénominateur nul donne « Non calculable ». Les résultats positifs seuls ne renseignent ni les faux négatifs nécessaires au rappel, ni les vrais négatifs nécessaires au taux classique de faux positifs. Les 21 confirmés, 6 faux positifs et 3 indéterminés de la démo sont fictifs.

[Grille vierge](../suivi-vulnerabilites/validation.csv) · [Dossier d’audit](dossier-audit.md)
