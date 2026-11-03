# Fiche mémo pour la soutenance

Le résultat de 1,16 Mt est un scénario industriel conditionnel. L'erreur mensuelle par rapport à la production réelle reste inconnue. Réponses développées en anglais dans le [guide de défense](DEFENSE_GUIDE.md).

| Objection | Réponse à retenir |
|---|---|
| Pourquoi B12−B11 plutôt que la radiance TOA ? | Contraste exploratoire construit sur les données L2A fournies. Aucune comparaison ne prouve sa supériorité. Tester L1C/radiance et L2A sur les mêmes scènes et labels. |
| Le signal vient-il vraiment du haut-fourneau ? | L'origine exacte n'est pas établie. Le hotspot proche du bord peut inclure la manipulation de matières chaudes. Vérifier les sources et ajouter des témoins industriels comparables. |
| Pourquoi les témoins sont-ils plus significatifs ? | Le test utilise les rangs. Une petite variation régulière peut mieux séparer les rangs qu'un grand signal intermittent. Les témoins révèlent un problème de spécificité. Leurs meilleures ruptures surviennent en novembre, pas à la date de BF1. |
| Comment contrôler saisonnalité et faux positifs ? | Périodes sans événement, témoins industriels appariés, critères d'amplitude et de persistance choisis sur entraînement, puis évaluation prospective indépendante. Le taux de fausses alertes reste inconnu. |
| D'où vient la charge BF2 de 75 % ? | Hypothèse d'analyste, constante et non calibrée. Le SWIR n'identifie pas le taux de charge. Des mesures de procédé ou de production sont nécessaires. |
| Pourquoi le HMM reste-t-il élevé sans pixels chauds ? | Il utilise un score continu, avec des distributions supposées et un lissage utilisant aussi le futur. Ce score peut rester positif sans dépasser les seuils des pixels chauds. Sa probabilité n'est pas calibrée sur le fonctionnement réel. |
| Une alerte fiable en une semaine ? | Performance non évaluée. Des trous d'observation atteignent dix jours; le test rétrospectif exige huit vues après la rupture. Une fréquence de publication hebdomadaire ne mesure pas le délai de détection. |
| Qu'a-t-on vérifié ? | Calculs, tests logiciels et reproduction des données fournies. La précision des tonnes, l'attribution physique et les performances d'alerte demandent une validation indépendante. |

## Chiffres à connaître

| Chiffre | Sens exact |
|---|---|
| 1,158 Mt | Total central juillet–décembre 2023, arrondi à 1,16 Mt |
| BF1 321 kt; BF2 836 kt | Contributions comptables en équivalent acier, sous hypothèses communes |
| BF2 55–90 % → 0,935–1,316 Mt | Sensibilité en maintenant les autres paramètres centraux |
| 381 kt, soit environ 33 % du central | Écart total entre les deux extrémités; aucune interprétation en ±33 % ou intervalle de confiance |
| Projet : p = .056 / .122 | Blocs de quatre / huit vues; significativité industrielle non établie |
| Public : p = .038 / .274 | Autre exécution; .274 conservé d'un ancien résultat dont la table détaillée manque |
| 57 / 73 | Dates conjointement utilisables / acquisitions fournies |
| 24,4 jours | Temps médian pour collecter huit vues futures aux départs éligibles; aucun délai d'alerte mesuré |
| 45 tests; 11 tables reproduites | Vérification logicielle dans le même environnement, sans vérité terrain mensuelle |

## Provenance à expliquer sans hésiter

La chaîne sur les images fournies et les calculs journaliers ont été relancés. Les observations publiques archivées ont servi à recalculer les résumés, sans nouveau retraitement de leurs pixels. Le backtest historique BF2 et certaines sensibilités publiques restent des résultats antérieurs partiellement reproductibles. Les notes du panel simulé ne constituent pas une validation externe.

Pour une seconde usine : obtenir les productions et événements indépendants, figer la méthode avant le test, puis mesurer erreur de tonnage, faux positifs, événements manqués et délai causal. Réviser les hypothèses à partir des données d'entraînement, sans exploiter les dates du site de test.

Les rangs de la slide 8 sont divisés par 57 : ils conservent l’ordre, pas l’amplitude SWIR de la slide 5. Le détecteur reste exploratoire. Le protocole inter-sites exige des productions mensuelles indépendantes qui ne sont pas disponibles ici. Sans elles, évaluer les événements documentés et les périodes sans événement, sans annoncer d’erreur en tonnes. Avec plusieurs usines, répéter le test en réservant une usine différente à chaque fois et recalibrer uniquement sur les autres.
