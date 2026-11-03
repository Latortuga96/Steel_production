# Notes du présentateur

Parcours principal : slides 1–19, environ 18–22 minutes puis questions. Les cinq slides de méthode se lisent de haut en bas, comme le workflow de référence. Les 19 slides de détail et la séparation d’annexe sont réservées aux questions.

Dans le HTML, appuyer sur **S**. Le PDF standard ne contient pas les notes ; ce fichier en fournit une copie lisible.

## Slide 1 — Ouverture · 20 s

**Ouverture · 20 s**

**À dire.** Je présente une étude de faisabilité sur Fos-sur-Mer, de juillet à décembre 2023. La question est de savoir ce que les images peuvent apporter au suivi industriel, puis ce qui reste nécessaire pour estimer des tonnes.

**Vigilance.** Annoncer dès le départ que 1,16 Mt est un scénario conditionnel, pas une mesure validée. Ne pas annoncer une précision que nous ne connaissons pas.

**Image de fond.** Véritable acquisition Sentinel-2 L2A fournie, dossier data/20230708T102601. Composition B12/B11/B8A, affichée sur une grille UTM31N de 20 m avec étirement fixe ; ce sont des fausses couleurs, pas une carte de température. Source : données Sentinel-2 Copernicus fournies pour le test. La transparence et le dégradé servent uniquement à la lisibilité du titre.

**Transition.** Présenter le besoin client et les consignes du test.

## Slide 2 — Le besoin client et les consignes · 60 s

**Le besoin client et les consignes · 60 s**

**À dire.** Des clients potentiels de QAIrbon souhaitent un produit capable d’estimer la production d’acier. Le test demande d’en étudier la faisabilité sur Fos-sur-Mer entre juillet et décembre 2023, à partir des images Sentinel-2 fournies. Je dois estimer les tonnes, apporter des éléments de qualité, déterminer la fréquence de suivi et discuter les limites et la généralisation. Je commence par le site et les données, puis le traitement et les résultats.

**Vigilance.** Aucun label mensuel de production du site n’a été trouvé : je distingue donc les observations satellites, les changements inférés et les charges supposées. Les résultats chiffrés seront présentés après la méthode. L’arrêt BF1 est un événement analysé, pas le besoin initial du client.

**Transition.** Localiser l’usine et ses installations pour comprendre ce qui est observable.

## Slide 3 — Localisation · 25 s

**Localisation · 25 s**

**À dire.** Montrer Fos-sur-Mer et l’environnement industriel. Le site transforme la fonte des hauts-fourneaux en acier dans une aciérie à oxygène. Le voisinage industriel rend importante l’attribution des signaux.

**Vigilance.** Une anomalie près d’un four peut provenir du soutirage, des laitiers ou d’autres opérations. Ne pas confondre proximité et identification certaine du procédé.

**Transition.** Passer de la carte régionale aux deux fours.

## Slide 4 — Vue du site · 40 s

**Vue du site · 40 s**

**À dire.** Comparer couleur naturelle et composite SWIR. Les contours servent à repérer les installations ; le SWIR met en évidence certains matériaux chauds à proximité.

**Vigilance.** Les fours sont séparés d’environ 249 m, mais leurs zones ne sont pas des enceintes thermiquement isolées. Les bandes SWIR restent à 20 m de résolution native.

**Transition.** Décrire le traitement de chaque acquisition.

## Slide 5 — Vue d’ensemble · 45 s

**Vue d’ensemble · 45 s**

**À dire.** Suivre simplement les quatre blocs de haut en bas. Les images donnent une série d’activité puis une date candidate de changement. Nous ajoutons ensuite des hypothèses industrielles définies séparément ; elles permettent un calcul quotidien et une somme sur six mois. Le total central est un scénario de 1,16 Mt.

**Vigilance.** Le bloc des hypothèses ne découle pas d’une mesure satellitaire de charge. L’intensité SWIR ne règle pas les tonnes par jour. Le HMM est une alternative diagnostique séparée, pas une étape de ce chemin principal.

**Transition.** Détailler d’abord comment une image devient un nombre d’activité.

## Slide 6 — Des pixels au proxy · 60 s

**Des pixels au proxy · 60 s**

**À dire.** Pour une date, nous contrôlons les pixels et gardons la vue seulement si la zone est suffisamment dégagée. Dans le tampon du four, nous prenons la moyenne des trois différences B12 moins B11 les plus élevées. Nous soustrayons la médiane de cette différence dans le fond local. En répétant cela, nous obtenons une série par four.

**Vigilance.** Les contours industriels viennent d’OSM ; les témoins ont été choisis sur l’image. Le fond local exclut les bâtiments proches et l’eau. Le top-3 vise une anomalie localisée mais reste un choix heuristique. Les rasters L2A fournis ne permettent pas d’isoler physiquement toute l’émission thermique.

**Transition.** Montrer comment on cherche une date dans ces séries.

## Slide 7 — Du proxy à la date · 60 s

**Du proxy à la date · 60 s**

**À dire.** L’algorithme essaie les positions admissibles d’une rupture et compare un modèle avec changement à un modèle sans changement. Il travaille sur les rangs afin de limiter l’influence des valeurs extrêmes. Le meilleur partage de BF1 est vers le 5 septembre, avec une médiane divisée par environ quatre. BF2 préfère le modèle sans rupture.

**Vigilance.** Il faut au moins huit vues de chaque côté. BIC et permutation par blocs ne fournissent pas une date certaine : p=0,056 et 0,122 avec des blocs plus longs, témoins également signalés, dates sensibles aux masques. Les documents confirment septembre à précision mensuelle ; l’analyste connaissait cet historique.

**Transition.** Expliquer maintenant le calcul industriel : il ajoute des hypothèses et ne convertit pas l’intensité du signal en taux de charge.

## Slide 8 — Exemple quotidien · 75 s

**Exemple quotidien · 75 s**

**À dire.** Prendre un seul four supposé actif. Une capacité de deux millions de tonnes de fonte par an, divisée par 365 et multipliée par 75 %, donne environ 4 110 tonnes de fonte liquide par jour. La fonte représente 85 % de la charge métallique, les autres 15 % étant de la ferraille : on divise donc par 0,85, ce qui donne 4 835 tonnes de charge. Le rendement de 94 % conduit à environ 4 545 tonnes d’acier brut par jour.

**Vigilance.** La fonte est le métal liquide sortant du haut-fourneau, la charge métallique ajoute la ferraille, et l’acier brut est le produit après les pertes métallurgiques. Les capacités et les pourcentages viennent du registre A01–A09 et restent des hypothèses pour 2023. Ce calcul ne dépend pas de l’amplitude du signal SWIR. Les nombres de la slide sont arrondis ; le code conserve la précision complète.

**Transition.** Combiner les deux fours, puis compter les jours avant et après la date candidate.

## Slide 9 — Des jours aux mois · 75 s

**Des jours aux mois · 75 s**

**À dire.** Avant le 5 septembre, les deux fours sont supposés à 75 %, soit environ 9 089 tonnes d’acier par jour pour le site. Ensuite BF2 garde 75 % et BF1 passe à un résiduel supposé de 3 %, soit environ 4 727 tonnes par jour. Septembre comporte quatre jours avant la date et vingt-six après, ce qui donne environ 159 247 tonnes. Sur le semestre, 66 jours avant et 118 après donnent 1 157 632 tonnes, soit 1,16 Mt.

**Vigilance.** La rupture situe le moment où le modèle change de charge ; le passage de 75 % à 3 % n’est pas appris sur l’image. Le plafond effectif est 4 Mt/an fois 90 %, soit 9 863 tonnes par jour : il ne contraint pas ces deux régimes centraux, mais le code l’applique quotidiennement avant les sommes. L’intensité SWIR ne module pas progressivement le débit dans ce scénario. L’exemple n’ajoute ni label ni validation du tonnage.

**Transition.** Revenir aux observations réelles et aux résultats ; le jury peut maintenant relier chaque résultat à son calcul.

## Slide 10 — Séries temporelles · 60 s

**Séries temporelles · 60 s**

**À dire.** BF1 baisse sur la plupart des vues, avec des événements isolés après la rupture. Les témoins changent eux aussi, à plus faible amplitude. Les diagnostics HMM et témoins restent disponibles dans la figure complète en annexe.

**Vigilance.** La figure simplifiée conserve toutes les observations exploitables BF1 et BF2 ; elle ne démontre ni température ni débit. Toutes les courbes doivent être lues avec leur jeu de données.

**Transition.** Quantifier le changement sans exagérer sa certitude. Les témoins et le HMM restent disponibles en annexe ; la figure principale conserve toutes les vues exploitables des deux fours.

## Slide 11 — Rupture · 60 s

**Rupture · 60 s**

**À dire.** Le meilleur partage du signal principal est vers le 5 septembre, entre les vues du 4 et du 6. La médiane passe d’environ 0,055 à 0,013, avec un gain BIC de 9,2.

**Vigilance.** p=0,056 avec quatre vues par bloc et 0,122 avec huit : ne pas dire « statistiquement significatif ». Les choix de masque et de variable déplacent la date. La documentation confirme septembre, pas le jour.

**Transition.** Montrer comment une date devient un scénario de tonnes.

## Slide 12 — Résultats mensuels · 60 s

**Résultats mensuels · 60 s**

**À dire.** Le central vaut environ 282 kt en juillet et août, puis 159 kt en septembre et 142–147 kt par mois ensuite, pour 1,16 Mt. Le passage à environ 52 % du rythme initial découle des charges, pas d’une mesure de débit par satellite.

**Vigilance.** La plage 0,56–2,32 Mt est une enveloppe de scénarios, sans probabilité. Sa borne basse additionne des minima mensuels qui ne forment pas forcément un scénario industriel unique.

**Transition.** Distinguer les trois plages présentées. Formulation à privilégier : « Capacity-based scenario informed by satellite change detection », jamais « production mesurée par satellite ».

## Slide 13 — Incertitude · 75 s

**Incertitude · 75 s**

**À dire.** Séparer : extrêmes de scénarios ; effet de la date de rupture à paramètres fixes ; bande ajustée au total annuel. La dernière donne 1,072–1,367 Mt avec une charge commune ajustée de 70,4–84,4 %.

**Vigilance.** Ce ne sont pas trois intervalles de confiance. La bande annuelle maintient notamment rendement et ferraille fixes, suppose le périmètre compatible avec Fos et une charge commune sur l’année. Chaque jour de déplacement du split vaut environ 4,4 kt sous les hypothèses centrales.

**Transition.** Résumer le niveau de preuve avant la fréquence de suivi. Les tests logiciels, témoins et vérifications rétrospectives sont détaillés en annexe.

## Slide 14 — Message central · 20 s

**Message central · 20 s**

**À dire.** Marquer une pause : le satellite fournit une indication sur la date d’un changement ; les tonnes viennent des charges supposées et du bilan matière.

**Vigilance.** Ne pas transformer la date approximative en détection certaine d’un arrêt. La valeur du projet est aussi d’identifier ce qui manque pour un produit fiable.

**Transition.** Répondre à la fréquence de surveillance.

## Slide 15 — Fréquence · 60 s

**Fréquence · 60 s**

**À dire.** Distinguer acquisition, vue exploitable et alerte. Sur juillet–décembre : médiane exploitable trois jours, p90 cinq jours, maximum dix jours. Huit vues futures demandent 24,4 jours en médiane parmi les départs non censurés.

**Vigilance.** Les 28 derniers départs sont censurés ; le maximum observé de 34,4 jours ne borne donc pas toutes les situations. Aucun délai d’alerte en ligne n’a été validé. Le suivi hebdomadaire est une proposition de produit. Les chiffres hivernaux viennent du backtest rapporté.

**Transition.** Classer les limitations selon leur impact sur les tonnes.

## Slide 16 — Limites et remèdes · 60 s

**Limites et remèdes · 60 s**

**À dire.** Les priorités sont les mesures mensuelles du site et la calibration du lien activité-production. Puis viennent la calibration des fausses alertes, l’échantillonnage des opérations intermittentes et les effets des nuages et de la saison.

**Vigilance.** Les totaux nationaux et arrivées portuaires sont du contexte, pas des labels de Fos. Le thermique nocturne reste sensible aux nuages ; le radar apporte un autre signal mais ne mesure pas la chaleur.

**Transition.** Expliquer ce qui serait réutilisable ailleurs.

## Slide 17 — Généralisation · 50 s

**Généralisation · 50 s**

**À dire.** La chaîne QA, extraction et analyse temporelle est réutilisable pour des sites BF–BOF après configuration des fours, de la projection, des géométries et des capacités. Je commencerais par deux ou trois sites avec quelques périodes documentées.

**Vigilance.** Le code actuel fixe UTM 31N et BF1/BF2. Un retraitement de Fos ne prouve pas le transfert à un autre site. EAF et DRI demandent des modèles d’observation et de procédé différents.

**Transition.** Conclure en répondant directement aux consignes.

## Slide 18 — Conclusion · 35 s

**Conclusion · 35 s**

**À dire.** Répéter les quatre réponses : scénario 1,16 Mt ; revue hebdomadaire envisageable ; précision des tonnes non établie ; transfert BF–BOF à tester. Les charges et capacités sont les hypothèses les plus déterminantes pour le résultat.

**Vigilance.** Ne pas terminer sur une promesse d’erreur chiffrée. L’ajustement annuel n’apporte pas de validation indépendante.

**Transition.** Ouvrir les questions. Priorité : labels de site et calibration des fausses alertes ; pistes de capteurs et détails en annexe.

## Slide 19 — Questions · 10 s

**Questions · 10 s**

**À dire.** Remercier puis inviter les questions. Garder à portée la fiche questions_jury.md et les annexes sur les modèles, la couverture et le bilan annuel.

**Vigilance.** Si un résultat n’a pas été validé, le dire clairement puis proposer le test qui permettrait de trancher.

**Transition.** Utiliser les annexes à la demande, sans les dérouler toutes.

## Slide 20 — Annexes

**Annexes**

**À dire.** Les annexes détaillent les données, la physique, les masques, les modèles et la cohérence annuelle. Choisir seulement la slide qui répond à la question.

**Vigilance.** La numérotation physique du PDF inclut les annexes ; le parcours principal s’arrête après 19 slides.

**Transition.** Revenir à la question précise du jury.

## Slide 21 — Images avant/après · 45 s

**Images avant/après · 45 s**

**À dire.** Montrer que BF1 présente des pixels chauds sur 11/22 dates avant le 5 septembre et 2/29 après, contre 14/22 puis 16/28 pour BF2 dans le retraitement public. Le contraste concerne une fréquence d’observations, pas une production.

**Vigilance.** Le seuil temporel vient des mêmes données. L’événement du 14 octobre est conservé ; la scène est très nuageuse et présente une saturation possible. Ne pas sélectionner seulement les images favorables.

**Transition.** Regarder toutes les dates et les témoins.

## Slide 22 — Séries temporelles · 60 s

**Séries temporelles · 60 s**

**À dire.** BF1 baisse sur la plupart des vues, avec des événements isolés après la rupture. Les témoins changent eux aussi, à plus faible amplitude. Le HMM garde une probabilité élevée malgré la raréfaction des pixels chauds.

**Vigilance.** Cette probabilité élevée révèle ici un problème de calibration du score et des émissions fixes ; elle ne démontre pas une chaleur résiduelle persistante. Toutes les courbes doivent être lues avec leur jeu de données.

**Transition.** Quantifier le changement sans exagérer sa certitude.

## Slide 23 — Assurance qualité · 60 s

**Assurance qualité · 60 s**

**À dire.** Présenter les contrôles comme des preuves sur des niveaux différents : intégrité des pixels, sensibilité, témoins, documents et reproductibilité. Les 41 tests et la reproduction de 11 tables soutiennent l’implémentation.

**Vigilance.** Ils ne mesurent pas l’erreur des tonnes. Les témoins sont parfois signalés ; le taux de fausses alertes reste non calibré. La reproduction n’inclut pas les sorties de détection des ruptures.

**Transition.** Présenter le backtest avec son statut de preuve.

## Slide 24 — Backtest rapporté · 60 s

**Backtest rapporté · 60 s**

**À dire.** Le compte rendu de la branche situe une baisse BF2 le 14 décembre 2022 et une hausse le 5 avril 2023. La baisse a un support plus fort, p=0,014 ; le redémarrage est faible, p=0,19. Les témoins végétalisés sont signalés trois fois sur quatre.

**Vigilance.** Les tables W1/W2 détaillées n’ont pas été retrouvées : ces chiffres sont rapportés, non reproduits indépendamment. Les fenêtres et la règle des huit vues favorisent une date proche des événements connus. Ce test ne valide pas les tonnes.

**Transition.** Énoncer la conclusion centrale de la méthode.

## Slide 25 — Prochaines étapes · 50 s

**Prochaines étapes · 50 s**

**À dire.** Mon ordre serait : obtenir des labels de site, archiver et reproduire le backtest, tester des alertes séquentielles, puis compléter par Landsat et des sources nocturnes ou logistiques. La fusion des sources devrait apporter des preuves complémentaires plutôt qu’un modèle plus complexe sans labels.

**Vigilance.** Sentinel-2C n’existait pas en 2023 : c’est une perspective de déploiement, pas une donnée disponible pour reconstruire cette période. Le radar peut renseigner des changements de stocks ; il ne donne pas directement un volume. Chaque nouvelle source doit être évaluée sur couverture, attribution et utilité.

**Transition.** Ouvrir les questions et garder les annexes disponibles.

## Slide 26 — Plan détaillé

**Plan détaillé**

**À dire.** Ce plan fournit la structure complète et situe les données et méthodes déplacées en annexe pour alléger le parcours oral.

**Vigilance.** Ne pas reprendre tout le plan pendant les questions.

**Transition.** Ouvrir directement la preuve demandée.

## Slide 27 — Historique annuel

**Historique annuel**

**À dire.** Les données publiées situent l’ordre de grandeur annuel. La valeur 2023 est 2,4 Mt pour l’unité Méditerranée ; les autres années n’ont pas toutes le même niveau de vérification.

**Vigilance.** La capacité de 4 Mt/an est une référence de 2025 appliquée provisoirement à 2023. Périmètre, année, arrondis et source doivent être conservés ; ne pas convertir ces chiffres en labels mensuels.

**Transition.** Montrer la chronologie industrielle si nécessaire.

## Slide 28 — Chronologie

**Chronologie**

**À dire.** L’historique distingue l’arrêt BF2 en décembre 2022, son redémarrage en avril 2023 et l’arrêt BF1 en septembre 2023. Les mois sont documentés ; les jours restent incertains.

**Vigilance.** Les dates documentaires ne sont pas injectées dans les fonctions de détection. Elles étaient néanmoins connues de l’analyste et ont servi à définir les fenêtres du backtest.

**Transition.** Distinguer mécanisme physique et indicateur calculé.

## Slide 29 — Physique du SWIR

**Physique du SWIR**

**À dire.** Le signal combine lumière réfléchie et émission des matériaux très chauds. La différence B12–B11 est un indicateur optique dont la valeur dépend également de la normalisation en réflectance et de la saison.

**Vigilance.** Ce schéma de corps noir explique le choix des bandes ; il ne constitue pas une inversion de température. Des matériaux chauds hors du four peuvent contribuer au signal.

**Complément radiométrique.** Le L2A fourni est une réflectance de surface et sert ici à un proxy empirique. Pour une analyse en radiance, repartir des L1C correspondants et des métadonnées solaires ; ne pas appliquer directement la conversion L1C aux valeurs L2A. Une radiance TOA reste un mélange de composantes et ne sépare pas seule émission thermique et réflexion. Aucun tel retraitement physique n’est revendiqué. Documentation : https://sentiwiki.copernicus.eu/web/s2-products

**Transition.** Décrire l’échantillonnage spatial exact.

## Slide 30 — Masques et fond

**Masques et fond**

**À dire.** Le tampon principal est de 40 m ; le fond est un anneau de 80–180 m. Nous retirons les bâtiments industriels proches et l’eau du fond. L’indicateur soustrait la médiane du fond à la moyenne des trois plus grandes différences dans la zone.

**Vigilance.** La sensibilité à 20/40/60 m et aux décalages d’un pixel teste une partie de l’incertitude géométrique. Absence de recouvrement des masques ne signifie pas absence de mélange physique.

**Transition.** Expliquer les modèles temporels.

## Slide 31 — Modèles temporels

**Modèles temporels**

**À dire.** Le détecteur cherche un seul changement bidirectionnel dans chaque fenêtre. Le HMM utilise deux distributions d’émission fixes, N(0,1) et N(3,1), un score borné et une durée moyenne supposée de 14 jours.

**Vigilance.** Le lissage avant-arrière utilise le futur. Ni ses probabilités ni les p-values exploratoires ne constituent des probabilités calibrées de fonctionnement industriel. Une seule rupture ne représente pas tous les arrêts possibles.

**Transition.** Préciser le rôle de chaque source.

## Slide 32 — Sources

**Sources**

**À dire.** Les images mesurent la réflectance ; OSM définit les zones ; les documents renseignent capacités et événements ; le registre d’hypothèses expose les choix de conversion. Le total annuel ne calibre pas le scénario principal.

**Vigilance.** Seule la bande annuelle optionnelle utilise le total 2023 pour ajuster la charge. Il faut annoncer cette distinction chaque fois que l’on parle de calibration.

**Transition.** Décrire le calendrier et les bandes.

## Slide 33 — Acquisitions

**Acquisitions**

**À dire.** Les 73 dates couvrent les six mois. Chaque acquisition fournit 12 bandes et un masque ; les bandes SWIR ont une résolution native de 20 m.

**Vigilance.** Le nuage global de la scène n’est pas la couverture nuageuse de la zone du four. La décision finale repose sur le contrôle des pixels de chaque zone.

**Transition.** Passer à la couverture effective.

## Slide 34 — Couverture

**Couverture**

**À dire.** Les deux fours passent ensemble les contrôles à 57 dates sur 73. Les comptes mensuels sont 13, 10, 10, 9, 7 et 8. La médiane des intervalles exploitables est trois jours.

**Vigilance.** Le retraitement public conserve seulement 50 dates conjointes et un p90 de sept jours. Ne pas mélanger ces statistiques avec celles du jeu fourni.

**Transition.** Expliquer les différences entre les deux traitements.

## Slide 35 — Retraitement public

**Retraitement public**

**À dire.** Même site, mêmes acquisitions, même code, mais grille et masque différents. Le split par défaut reste au 5 septembre ; avec d’autres tampons, il passe à la mi-août.

**Vigilance.** Ce n’est pas une validation indépendante. Le tonnage central identique suit mécaniquement de la même date et des mêmes paramètres. Le retraitement public avait terminé ses tables avant une erreur de comptabilité finale.

**Transition.** Montrer les signaux mensuels si la question porte sur leur variabilité.

## Slide 36 — Médianes mensuelles

**Médianes mensuelles**

**À dire.** BF1 présente une baisse durable des médianes ; BF2 reste variable et n’a pas de rupture préférée par BIC. Les deux courbes ne sont pas des séries de tonnage.

**Vigilance.** Les médianes résument seulement les dates exploitables, sept à treize par mois. Elles ne représentent pas une intégration continue du fonctionnement.

**Transition.** Comparer les trois scénarios de production.

## Slide 37 — Comparaison des modèles

**Comparaison des modèles**

**À dire.** M0 sans satellite donne 1,51 Mt, M1 optique donne 1,63 Mt, M1_split donne 1,16 Mt. M1_split utilise la rupture, tandis que M1 utilise des probabilités optiques interprétées comme fonctionnement.

**Vigilance.** L’écart de 41 % entre M1 et M1_split n’est pas une erreur mesurée. Sans vérité terrain, on ne peut pas affirmer que M1_split est quantitativement meilleur. M1 est écarté car sa calibration et sa cohérence opérationnelle sont insuffisantes.

**Transition.** Utiliser le total annuel comme contrôle de cohérence.

## Slide 38 — Cohérence annuelle

**Cohérence annuelle**

**À dire.** 2,4 moins 1,16 donne environ 1,24 Mt pour janvier–juin si les périmètres correspondent. Cette arithmétique vérifie un ordre de grandeur sans fournir les productions mensuelles.

**Vigilance.** Ce résidu n’est ni observé ni reconstruit à partir des images. Le reporting Méditerranée inclut Saint-Chély en finition. La bande ajustée à l’année est un exercice distinct, explicitement calibré.

**Transition.** Revenir à ce qui est démontré et à ce qui manque.

## Slide 39 — Portée des conclusions

**Portée des conclusions**

**À dire.** Nous montrons une extraction séparée, un changement optique compatible avec l’historique et un calcul auditable de scénarios. Nous ne démontrons ni erreur mensuelle de tonnage, ni taux de fausses alertes, ni transfert multi-sites.

**Vigilance.** Répondre aux critiques par le niveau exact de preuve, puis par l’expérience suivante : labels indépendants, test séquentiel, archive complète du backtest et sites laissés hors calibration.

**Transition.** Terminer la réponse sur une action vérifiable.
