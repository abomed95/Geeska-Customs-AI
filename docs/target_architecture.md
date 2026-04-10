# Architecture cible - Geeska Customs AI

## Objectif

Definir l'architecture cible d'une plateforme d'inspection douaniere basee sur API, ou la demo Streamlit n'est qu'une couche de presentation et non le coeur du systeme.

## Positionnement

Le systeme vise a produire une inspection visuelle reproductible, traçable et supervisable, avec separation claire entre :

- acquisition de la preuve
- analyse automatique
- comparaison au manifeste
- revue humaine
- decision finale
- conservation de la trace

## Architecture cible

```mermaid
flowchart TD
    UI["Streamlit Demo / Web Admin / Mobile Field App"] --> API["FastAPI Inspection API"]

    API --> AUTH["Auth & Role Control"]
    API --> INSPECT["Inspection Orchestrator"]
    API --> AUDIT["Audit & Risk Engine"]
    API --> REPORT["Report Service"]
    API --> LOGS["Audit Log Service"]

    INSPECT --> MODEL["Model Inference Service"]
    MODEL --> WEIGHTS["Custom Customs Detection Model"]

    API --> DB["Operational Database"]
    REPORT --> STORE["Evidence & Report Storage"]
    LOGS --> DB
    AUDIT --> DB
    INSPECT --> DB
```

## Description des blocs

### 1. Streamlit Demo / Web Admin / Mobile Field App

Couche de presentation pour :

- capture d'image
- consultation du resultat
- validation humaine
- telechargement des rapports
- supervision de l'historique

### 2. FastAPI Inspection API

Point d'entree unique pour :

- creation d'une inspection
- upload de la preuve image
- lancement de l'analyse
- comparaison au manifeste
- validation
- recuperation de rapports et historique

### 3. Inspection Orchestrator

Bloc applicatif qui coordonne :

- chargement du manifeste
- preparation de l'image
- appel au modele
- transformation du resultat
- persistance des artefacts

### 4. Model Inference Service

Service dedie a la vision artificielle :

- chargement du modele
- versioning du modele
- inference
- comptage des objets
- estimation de qualite

Ce composant doit etre remplaçable sans casser l'API. Le backend ne doit pas dependre d'un seul type de modele.

### 5. Audit & Risk Engine

Moteur de comparaison entre :

- quantites declarees
- quantites detectees
- marchandises manquantes
- marchandises inattendues
- differences critiques

Il calcule :

- un statut
- un score de risque
- des recommandations operatoires

### 6. Report Service

Generation de livrables :

- PDF
- Excel
- futur export JSON signe

### 7. Audit Log Service

Service de traçabilite pour enregistrer :

- auteur
- date et heure
- action
- version du modele
- version des regles d'audit
- justification d'une correction humaine

### 8. Operational Database

Stockage relationnel des :

- inspections
- utilisateurs
- roles
- manifestes
- resultats d'analyse
- validations
- liens vers les preuves

### 9. Evidence & Report Storage

Stockage des preuves non structurees :

- image originale
- image annotee
- rapports
- exports
- hash de verification

## Flux metier cible

1. L'agent cree une inspection.
2. Il charge ou capture l'image.
3. Le manifeste est associe au dossier.
4. L'API lance l'inference.
5. Le systeme compte les objets detectes.
6. Le moteur d'audit compare manifeste et realite.
7. Un score de risque et un statut sont produits.
8. Un superviseur peut valider ou corriger avec justification.
9. Le dossier complet est historise et exportable.

## Exigences anti-corruption

Pour etre credible en environnement douanier, le systeme cible doit integrer :

- horodatage de chaque inspection
- identite de l'utilisateur ayant capture ou valide
- conservation de l'image source
- conservation du manifeste utilise
- conservation de la version du modele
- conservation de la version des regles
- journalisation de toute correction
- absence de suppression silencieuse
- possibilite de revue superviseur
- piste d'audit exploitable a posteriori

## Exemples d'endpoints cibles

### Inspection

- `POST /api/v1/inspections`
- `POST /api/v1/inspections/{inspection_id}/image`
- `POST /api/v1/inspections/{inspection_id}/manifest`
- `POST /api/v1/inspections/{inspection_id}/analyze`
- `POST /api/v1/inspections/{inspection_id}/compare`
- `POST /api/v1/inspections/{inspection_id}/validate`
- `GET /api/v1/inspections/{inspection_id}`
- `GET /api/v1/inspections`

### Reports and logs

- `GET /api/v1/inspections/{inspection_id}/reports`
- `GET /api/v1/audit-logs`
- `GET /api/v1/model-versions`

## Donnees minimales a tracer

Chaque inspection devrait stocker au minimum :

- inspection_id
- manifest_id
- source_image_path
- annotated_image_path
- created_at
- analyzed_at
- created_by
- model_name
- model_version
- confidence_threshold
- detection_summary
- audit_summary
- validation_status
- validated_by
- validation_comment

## Choix techniques recommandes pour l'industrialisation

- FastAPI pour l'API applicative
- PostgreSQL pour la base de production
- stockage objet pour les images et rapports
- Redis ou file de jobs pour les traitements asynchrones
- service IAM ou RBAC pour les roles
- moteur de model serving versionne

## Relation avec le depot actuel

Le depot actuel contient deja plusieurs briques reutilisables :

- les services de detection
- les services d'audit
- la generation de rapports
- la persistence locale
- la demonstration Streamlit

La prochaine etape naturelle consiste a extraire ces services vers une couche API sans casser la demo.
