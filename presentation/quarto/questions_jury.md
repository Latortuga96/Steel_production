# Préparation aux questions du jury

Réponses en français pour préparer une présentation en anglais. Les numéros renvoient aux pages du PDF corrigé : 19 slides principales, puis les annexes. Répondre d’abord en une phrase, puis ouvrir une preuve si nécessaire.

## Les chiffres à connaître

| Sujet | Chiffre et interprétation |
|---|---|
| Scénario central juillet–décembre | 1,16 Mt d’acier brut ; pas une production mesurée |
| Mois centraux, en kt | 282 / 282 / 159 / 147 / 142 / 147 |
| Modèles | M0 : 1,51 Mt ; M1 : 1,63 Mt ; M1_split : 1,16 Mt |
| Couverture du jeu fourni | 57/73 dates conjointement exploitables ; 78,1 % |
| Intervalles exploitables | médiane 3 j ; p90 5 j ; maximum 10 j, juillet–décembre |
| Rupture BF1 principale | vers le 5 septembre ; vues du 4 et du 6 ; p=0,056, ou 0,122 avec blocs plus longs |
| Hypothèses centrales | 2 Mt/an de fonte par four ; charge 75 % ; résiduel BF1 3 % ; ferraille 15 % ; rendement 94 % |
| Plafond effectif | 4 Mt/an × 90 % = 3,6 Mt/an ; non contraignant au central |
| Bande ajustée à l’année | 1,072–1,367 Mt ; charge commune ajustée 70,4–84,4 % ; pas un intervalle de confiance |
| Collecte de huit vues futures | médiane 24,4 j ; 156 départs observables, 28 censurés ; pas un délai d’alerte |
| Logiciel | 41 tests ; reproduction de 11 tables à tolérance 1e-12 |

## 1. Vous annoncez 1,16 Mt : quelle est l’erreur réelle ?

**Réponse.** Je ne peux pas la mesurer sans production indépendante du site. Le chiffre est un scénario conditionnel auditable, compatible avec l’ordre de grandeur annuel, pas une prédiction à précision connue.

**Si on insiste.** Je ne donnerais ni ±10 %, ni MAPE, ni intervalle à 95 %. La priorité est d’obtenir des labels de site avant de promettre une performance. **Slides : 12, 13, 23, 38, 39.**

## 2. Qu’apporte le satellite si les tonnes viennent des hypothèses ?

**Réponse.** Il apporte une indication sur la date du changement et permet de différencier l’activité des deux zones de fours. Il transforme un scénario uniforme dans le temps en scénario comportant une rupture.

**Si on insiste.** À paramètres identiques, chaque jour de déplacement de la rupture vaut environ 4,4 kt sur le semestre. L’amplitude de la baisse de production, elle, est imposée par les charges. **Slides : 11, 12, 13, 37.**

## 3. Pourquoi 75 % de charge et 3 % après la rupture ?

**Réponse.** Ce sont des choix de scénario, pas des valeurs mesurées ni apprises. Le résiduel permet de ne pas imposer automatiquement zéro production lorsque le proxy baisse.

**Si on insiste.** Je présente les variantes et le registre A01–A10 ; je n’utiliserais pas l’intensité SWIR pour affirmer un pourcentage de charge. Les capacités et charges doivent être renseignées ou calibrées avec l’exploitant. **Slide : 8.**

## 4. Le modèle est-il implicitement ajusté aux 2,4 Mt annuelles ?

**Réponse.** Le scénario principal ne l’est pas : le total annuel ne sert pas à régler ses paramètres. Une analyse séparée ajuste volontairement une charge commune au total annuel.

**Si on insiste.** La compatibilité ne rend pas les hypothèses indépendantes de tout jugement de l’analyste. La bande 1,07–1,37 Mt est une analyse conditionnelle calibrée, pas une validation du central. **Slides : 13, 32, 38.**

## 5. Pourquoi ne pas simplement diviser les 2,4 Mt par deux ?

**Réponse.** Cela imposerait une production constante entre les semestres et masquerait les arrêts et redémarrages. Le total annuel seul ne permet pas d’identifier une allocation mensuelle unique.

**Si on insiste.** 1,2 Mt serait un point de comparaison naïf, pas une vérité terrain. L’écart entre 1,16 et 1,2 ne représente donc pas l’erreur du modèle. **Slides : 27, 28, 38.**

## 6. Pourquoi le SWIR plutôt que le visible ?

**Réponse.** Les matériaux très chauds contribuent au signal SWIR, ce qui rend ces bandes utiles pour suivre certaines opérations autour des fours. Le visible sert surtout à situer les installations et à contrôler les scènes.

**Si on insiste.** La réflectance combine réflexion solaire et possible émission thermique ; ce n’est pas une température. La saison, les matériaux, les angles et les opérations voisines restent des facteurs de confusion. **Slides : 4, 29.**

## 7. Pourquoi la moyenne des trois pixels les plus élevés ?

**Réponse.** Elle cible une anomalie localisée sans dépendre d’un seul maximum. Le fond local cherche à retirer une partie du signal commun à l’environnement.

**Si on insiste.** Le fond soustrait est la médiane de B12–B11 dans l’anneau, pas la même statistique top-3. Ce choix reste heuristique et doit être évalué contre d’autres variables et paramètres. **Slide : 30.**

## 8. Comment traiter les nuages et les données manquantes ?

**Réponse.** Nous appliquons le masque nuageux et une marge, filtrons les bords et valeurs aberrantes, puis exigeons 80 % de zone exploitable. Les observations invalides restent inconnues.

**Si on insiste.** CM=0 signifie clair pour les données fournies malgré son étiquette nodata. Les modèles ajoutent ensuite leurs propres hypothèses temporelles : absence de mesure ne veut pas dire absence d’hypothèse sur la production. **Slides : 6, 33, 34.**

## 9. Les deux hauts-fourneaux sont-ils réellement séparables ?

**Réponse.** Les zones d’extraction ne se recouvrent pas et les centres sont distants d’environ 249 m. Cela permet un échantillonnage séparé.

**Si on insiste.** Cela ne prouve pas l’isolation des procédés : les laitiers, le soutirage, le mélange spatial et l’erreur de localisation peuvent contribuer. Les tests de tampons et de décalages sont donc essentiels. **Slides : 4, 30.**

## 10. Pourquoi un seul changement et pourquoi cette date ?

**Réponse.** Avec une série courte, j’ai privilégié un détecteur simple et interprétable : un partage bidirectionnel fondé sur les rangs, au moins huit vues par segment, comparé à l’absence de rupture.

**Si on insiste.** Le 5 septembre est le meilleur partage du proxy principal, pas le jour observé d’un arrêt. D’autres masques et variables déplacent la date ; un seul changement ne représente pas toute la variabilité opérationnelle. **Slides : 11, 31, 35.**

## 11. p=0,056 : pourquoi retenir le changement ?

**Réponse.** Je le retiens comme scénario exploratoire appuyé par l’amplitude et la documentation, sans revendiquer une significativité formelle. Le résultat est sensible aux blocs et non corrigé pour toutes les comparaisons.

**Si on insiste.** Une hypothèse sans réduction BF1 fait partie des scénarios extrêmes. Le choix du scénario central est un jugement documenté, pas une décision statistique certaine. **Slides : 11, 12, 13.**

## 12. Les témoins sont aussi détectés : est-ce un échec ?

**Réponse.** C’est une limite réelle du détecteur : il repère des changements qui ne sont pas forcément industriels. Une statistique de rupture élevée ne suffit pas à attribuer un arrêt.

**Si on insiste.** Il faut calibrer une règle complète sur des périodes et sites indépendants, en combinant amplitude, fréquence de pixels chauds et contexte. Choisir un seuil après avoir vu ces mêmes témoins ne constituerait pas une validation. **Slides : 10, 11, 23, 24.**

## 13. Pourquoi avoir essayé puis écarté le HMM ?

**Réponse.** Il permettait d’exprimer une persistance temporelle malgré des observations irrégulières. Mais ses émissions fixes et l’échelle du score produisent ici des probabilités élevées même lorsque les pixels chauds deviennent rares.

**Si on insiste.** Il ne faut pas interpréter cet artefact comme de la chaleur persistante ni comme une probabilité calibrée de fonctionnement. Un HMM calibré avec des états indépendamment documentés resterait une piste. **Slides : 10, 31, 37.**

## 14. Le backtest démontre-t-il la performance ?

**Réponse.** Le compte rendu rapporte une baisse forte et un redémarrage faible sur BF2 ; il ne valide pas les tonnes. Les tables détaillées manquent, donc je ne présente pas ses chiffres comme indépendamment reproduits.

**Si on insiste.** Les mois étaient connus et les fenêtres contraignent les dates possibles. Il faudrait archiver entrées, sorties, configurations et empreintes, reproduire le test, puis évaluer des fenêtres et des sites indépendants. **Slide : 24.**

## 15. Le retraitement public donnant le même résultat est-il indépendant ?

**Réponse.** Non : mêmes acquisitions, site, code et analyste. Il teste surtout la sensibilité à une autre grille et à un autre masque.

**Si on insiste.** Le même tonnage suit de la même date et des mêmes paramètres. Les masques alternatifs déplacent justement la date, et la couverture conjointe passe de 57 à 50 vues. **Slide : 35.**

## 16. Que représentent les différentes plages d’incertitude ?

**Réponse.** Des ensembles de scénarios répondant à des hypothèses différentes. L’enveloppe 0,56–2,32 Mt combine des extrêmes ; la sensibilité de date fixe les paramètres ; la bande annuelle ajuste une charge commune.

**Si on insiste.** Aucune n’a une couverture statistique validée. La bande annuelle ne varie pas tout et l’enveloppe basse n’est pas nécessairement réalisable avec un modèle unique sur tous les mois. **Slide : 13.**

## 17. Comment gérez-vous la conversion fonte–acier et le plafond ?

**Réponse.** La charge métallique vaut fonte divisée par un moins la part de ferraille. J’applique le rendement puis le plafond quotidien de l’aciérie, avant de sommer les mois.

**Si on insiste.** La correction empêche une capacité disponible après la rupture de compenser artificiellement un dépassement antérieur. Un test de régression vérifie ce cas : septembre à 75 % de disponibilité donne environ 155 766 t, au lieu de 159 247 t avec l’ancien plafonnement mensuel. **Slides : 8, 9 ; code : production.py.**

## 18. Quelle fréquence pouvez-vous promettre au client ?

**Réponse.** Je peux décrire la couverture constatée : trois jours en médiane et jusqu’à dix jours sans vue exploitable sur juillet–décembre. Une revue hebdomadaire avec indicateur de qualité est une proposition raisonnable à tester.

**Si on insiste.** Je ne promets pas un délai d’alerte de 3,5 semaines : c’est le temps médian pour réunir huit vues, avec censure en fin de période. Le détecteur actuel est rétrospectif. **Slides : 15, 34.**

## 19. Quelles données amélioreraient le plus le résultat ?

**Réponse.** Des mesures mensuelles de site sur acier, fonte et ferraille, avec les arrêts et capacités datés. Elles permettraient de calibrer et surtout de mesurer l’erreur.

**Si on insiste.** Sans elles, Landsat complète les observations et le thermique nocturne peut apporter un contrôle indépendant de certaines anomalies. Le radar et l’AIS sont des indices complémentaires à valider, pas des tonnes directement observées. **Slides : 16, 25.**

## 20. Pourquoi ne pas utiliser un réseau neuronal ?

**Réponse.** Nous avons peu d’observations et aucun label mensuel de production du site. Un modèle plus flexible pourrait apprendre la saison, les nuages ou les hypothèses sans améliorer l’identification du tonnage.

**Si on insiste.** Je commencerais par une régression simple calibrée, avec une séparation stricte des périodes et sites d’entraînement et d’évaluation. La complexité supplémentaire devrait prouver son utilité sur ces jeux indépendants. **Slides : 16, 17, 31.**

## 21. Comment passer de Fos à cinquante sites ?

**Réponse.** Paramétrer projection, liste des fours, zones et capacités ; automatiser les contrôles ; tester d’abord deux ou trois sites avec données de référence avant d’étendre.

**Si on insiste.** Suivre couverture, fausses alertes, erreur temporelle et erreur de tonnage séparément. Une calibration évaluée en laissant des sites entiers de côté est nécessaire ; le code ne suffit pas à prouver le transfert. **Slide : 17.**

## 22. Et les aciéries électriques ou les procédés DRI ?

**Réponse.** Leurs procédés et signaux observables diffèrent. On peut réutiliser une partie de la préparation géospatiale, mais pas transposer automatiquement la relation entre fours, activité et tonnage.

**Si on insiste.** Définir d’abord les opérations visibles et les données disponibles pour chaque procédé, puis construire un bilan matière et un modèle d’observation adaptés. **Slide : 17.**

## 23. Que prouvent les 41 tests et la reproduction ?

**Réponse.** Ils vérifient des propriétés du traitement et du calcul : masque, valeurs manquantes, bilans matière, plafonds, calendrier et cohérence des sorties. La copie vierge reproduit 11 tables à tolérance numérique 1e-12.

**Si on insiste.** Ils ne donnent ni erreur réelle de tonnage ni taux de fausses alertes. La reproduction actuelle exclut les sorties de détection des ruptures ; elle doit être étendue pour couvrir ces décisions. **Slide : 23.**

## 24. Vous avez utilisé l’IA : quelle est votre contribution ?

**Réponse à personnaliser avant l’entretien.** Expliquer exactement les outils réellement utilisés et les tâches confiées, puis les décisions que vous avez personnellement vérifiées. Ne pas reprendre une contribution suggérée si vous ne pouvez pas l’expliquer.

**À savoir démontrer.** Le calcul du proxy, la sémantique CM=0, la séparation M1/M1_split, le plafonnement quotidien et la différence entre validation du code et validation industrielle. Choisir un exemple concret que vous savez refaire. Le PDF de consignes exige de comprendre le code ; il autorise les outils IA.

## 25. Pourquoi utiliser le L2A plutôt que des radiances TOA ?

**Réponse.** Le test fournit du L2A ; j’ai utilisé ses réflectances de surface pour construire un indicateur empirique et comparer des dates. Je ne présente pas B12–B11 comme une mesure d’émission thermique pure. Le L1C contient de la réflectance au sommet de l’atmosphère, dont la conversion en radiance demande notamment l’irradiance de bande et l’angle solaire. La formule du L1C ne s’applique pas directement à des réflectances L2A. [Documentation Copernicus](https://sentiwiki.copernicus.eu/web/s2-products).

**Si on insiste.** Pour tester un modèle physique, je comparerais les L1C correspondants en radiance, les géométries solaires et les indicateurs atmosphériques. Cela ne sépare pas automatiquement émission, réflexion et atmosphère : il faut expliciter ces composantes, la réponse spectrale, les hypothèses de fond et les paramètres non identifiables. Ce retraitement n’a pas été réalisé ici. **Slides : 29, 30.**

## 26. Comment exclure saturation ou mauvaise attribution du point chaud ?

**Réponse.** Je ne peux pas les exclure avec certitude. Le plateau supérieur est un indicateur heuristique, pas une preuve de saturation ; le point chaud près du bord de BF1 peut provenir d’opérations voisines.

**Si on insiste.** Vérifier les masques qualité et métadonnées des produits d’origine, retirer les vues suspectes et refaire l’analyse, puis comparer tampons, déplacements d’un pixel et zones de soutirage/laitier cartographiées. Les tests déjà faits montrent justement que les masques déplacent la rupture. Les produits SAFE transportent des informations qualité utiles, absentes des seuls rasters fournis. [Documentation des produits](https://sentiwiki.copernicus.eu/web/s2-products). Cela limite l’attribution physique ; il faut le dire au jury. **Slides : 21, 29, 30, 35.**

## 27. “So what did you actually estimate from satellite observations?”

**Réponse courte en anglais.** “The satellite observations provided evidence of a change in blast-furnace activity, not a direct measurement of steel output. I translated that evidence into capacity-based production scenarios using explicit assumptions. Without monthly site measurements, I cannot claim a validated tonnage prediction. The next steps are to calibrate false alarms and the activity-to-production relationship on independent labelled periods and sites.”

**Si on insiste.** La détection elle-même reste exploratoire : p marginal, témoins également signalés, date sensible au masque. Ne pas remplacer une surestimation de la précision du tonnage par une surestimation de la certitude de détection. **Slides : 11, 12, 14, 39.**

## Trois réponses à répéter sans hésiter

- « Je ne connais pas encore l’erreur sur les tonnes ; il manque des labels indépendants du site. »
- « Le satellite apporte une indication de changement ; les charges supposées déterminent l’amplitude en tonnes. »
- « Pour en faire un produit, je dois calibrer et tester les alertes en ligne, puis le transfert à d’autres sites. »

## Répétition avant l’entretien

1. Faire un passage de 18–22 minutes sans lire les notes intégralement.
2. S’exercer à répondre aux questions 1, 2, 3, 11, 12 et 14 en moins de 45 secondes chacune.
3. Ouvrir les annexes 30, 31, 35, 37 et 38 à la demande.
4. Préparer un parcours de 10 minutes : 1, 2, 4, 5, 8, 9, 10, 12, 13, 15, 16, 18, 19.
5. Vérifier le mode présentateur avec S et disposer du PDF en secours ; les notes sont aussi dans notes_presentateur.md.
