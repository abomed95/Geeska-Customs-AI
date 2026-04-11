# Pack d'evaluation - Geeska Customs AI

## Objectif

Ce pack sert a evaluer le prototype dans une logique de demonstration professionnelle.

Il permet de verifier :

- la robustesse du flux technique
- la qualite des detections
- la coherence du comptage
- la pertinence de la comparaison manifeste / realite
- la credibilite du score de risque

Le modele actuel reste generique. Le pack distingue donc :

- les scenarii ou le prototype peut deja produire une demonstration convaincante
- les scenarii qui montrent clairement la necessite d'un modele douanier specialise

## Fichiers fournis

- manifeste de test : [data/evaluation_manifest.csv](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\data\evaluation_manifest.csv)
- grille de notation : [data/evaluation_scorecard.csv](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\data\evaluation_scorecard.csv)

## Liste precise de 10 photos a chercher

### T01 - Camion isole

- nom conseille : `test_01_truck_yard.jpg`
- mots-clés : `truck logistics yard daylight`
- objet attendu : `1 truck`
- objectif : verifier qu'un objet logistique majeur est bien detecte
- difficulte : facile

### T02 - Deux personnes visibles

- nom conseille : `test_02_two_people.jpg`
- mots-clés : `two warehouse workers standing`
- objet attendu : `2 person`
- objectif : verifier le comptage sur une classe generaliste bien reconnue
- difficulte : facile

### T03 - Bouteilles visibles

- nom conseille : `test_03_bottles_table.jpg`
- mots-clés : `water bottles on table`
- objet attendu : `2 bottle`
- objectif : tester la precision sur petits objets connus du modele
- difficulte : facile

### T04 - Telephone tenu en main

- nom conseille : `test_04_phone_hand.jpg`
- mots-clés : `person holding cell phone close up`
- objet attendu : `1 cell phone` et `1 person`
- objectif : tester la detection fine d'un objet petite taille avec contexte humain
- difficulte : facile a moyenne

### T05 - Cartons simples separes

- nom conseille : `test_05_boxes_simple.jpg`
- mots-clés : `cardboard boxes isolated warehouse`
- objet attendu : `4 box`
- objectif : premier test proche du cas douanier de comptage de colis
- difficulte : moyenne
- attente realistic : resultat incertain avec le modele generique

### T06 - Camion et personnes

- nom conseille : `test_06_truck_people.jpg`
- mots-clés : `truck loading workers logistics`
- objet attendu : `1 truck` et `2 person`
- objectif : valider le comptage multi-classes dans une scene logistique
- difficulte : moyenne

### T07 - Palette avec cartons

- nom conseille : `test_07_pallet_boxes.jpg`
- mots-clés : `pallet wrapped boxes warehouse`
- objet attendu : `4 box`
- objectif : cas metier plus proche d'un vrai controle logistique
- difficulte : moyenne a difficile
- attente realistic : sous-detection probable sans modele specialise

### T08 - Scene mixte entrepot

- nom conseille : `test_08_warehouse_mixed.jpg`
- mots-clés : `warehouse boxes people forklift`
- objet attendu : `2 person` et `4 box`
- objectif : evaluer l'efficacite dans une scene chargee
- difficulte : difficile

### T09 - Faible lumiere

- nom conseille : `test_09_low_light_boxes.jpg`
- mots-clés : `low light warehouse boxes`
- objet attendu : `4 box`
- objectif : tester la robustesse en condition terrain degradee
- difficulte : difficile

### T10 - Objets partiellement caches

- nom conseille : `test_10_occluded_cargo.jpg`
- mots-clés : `occluded cargo boxes port`
- objet attendu : `4 box` et `1 person`
- objectif : mesurer les limites du prototype sur scene douaniere realiste
- difficulte : difficile

## Manifeste CSV adapte a ces tests

Le manifeste fourni dans [data/evaluation_manifest.csv](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\data\evaluation_manifest.csv) contient :

```csv
label,expected_quantity
truck,1
person,2
bottle,2
cell phone,2
box,4
```

Conseil d'usage :

- pour les tests simples, tu peux garder ce manifeste global
- pour une demonstration plus rigoureuse, cree un manifeste specifique par scenario
- pour les photos de cartons et palettes, garde bien en tete que `box` est une approximation de demonstration et non une classe douaniere fiable a ce stade

## Grille d'evaluation professionnelle

La grille CSV [data/evaluation_scorecard.csv](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\data\evaluation_scorecard.csv) sert a documenter chaque essai.

Colonnes a renseigner :

- `test_id` : identifiant du scenario
- `image_name` : nom de l'image utilisee
- `scenario` : type de scene
- `search_keywords` : mots-clés utilises pour trouver l'image
- `expected_objects` : verite terrain attendue
- `detected_objects` : objets detectes par le prototype
- `counting_accuracy` : note de `0` a `100`
- `audit_relevance` : note de `0` a `100`
- `average_confidence` : confiance moyenne retournee par l'IA
- `quality_flag` : `OK`, `REVIEW_REQUIRED`, `LOW_CONFIDENCE_ONLY`, `NO_DETECTION`
- `status` : `OK`, `ALERTE`, `CRITIQUE`
- `result` : `SUCCES`, `PARTIEL`, `ECHEC`
- `comments` : observations qualite, confusion, angles morts

## Methode de notation recommandee

### 1. Performance technique

Attribuer une note sur 100 selon :

- ouverture image sans erreur
- annotation visible
- resultats affiches
- rapport generable

### 2. Precision de comptage

Attribuer une note sur 100 selon :

- exactitude du nombre
- absence de faux positifs majeurs
- absence de sous-detection critique

### 3. Pertinence d'audit

Attribuer une note sur 100 selon :

- ecarts bien identifies
- statut d'audit coherent
- score de risque utile pour un superviseur

## Seuils de lecture pour la soutenance

- `80 a 100` : demonstration convaincante sur ce scenario
- `60 a 79` : resultat exploitable mais sous supervision humaine
- `40 a 59` : resultat partiel, utile surtout pour montrer les limites actuelles
- `0 a 39` : scenario non couvert par le modele actuel

## Narratif recommande pour la demonstration

### Ce que le prototype sait deja montrer

- pipeline complet d'inspection
- upload et preuve visuelle
- detection automatique de certaines classes generalistes
- comparaison au manifeste
- score de risque
- generation de rapports
- historique traçable

### Ce que le prototype ne doit pas sur-promettre

- comptage fiable de cartons douaniers en environnement complexe
- detection robuste de palettes et colis metier
- preuve juridiquement opposable sans couche de gouvernance supplementaire

### Message executive a porter

Le prototype prouve la faisabilite du schema cible :

- acquisition image
- analyse automatique
- comparaison manifeste / realite
- generation d'une trace d'audit

La prochaine etape strategique est l'entrainement d'un modele douanier local specialise sur :

- cartons
- palettes
- colis
- marchandises frequentes dans les corridors regionaux

## Procedure de demonstration

1. Lance l'application Streamlit.
2. Charge une image du pack.
3. Importe le manifeste CSV.
4. Regle le seuil de confiance entre `0.25` et `0.40` pour l'exploration.
5. Lance l'analyse.
6. Observe :
   - image annotee
   - objets detectes
   - quantites par classe
   - confiance moyenne
   - statut d'audit
7. Renseigne la grille d'evaluation.
8. Conclus sur la maturite du scenario.

## Sources d'images recommandees

- [Unsplash](https://unsplash.com)
- [Pexels](https://www.pexels.com)
- [Pixabay](https://pixabay.com)

Utilise en priorite des images :

- nettes
- en JPG ou PNG
- avec objets visibles en entier
- avec eclairage correct pour les premiers tests
