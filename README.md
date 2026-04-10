# Geeska Customs AI

Geeska Customs AI est un prototype de plateforme d'inspection douaniere assistee par intelligence artificielle, concu pour les operations de controle au port, aux frontieres terrestres et sur les corridors logistiques regionaux autour de Djibouti.

La demonstration actuelle repose sur Streamlit pour visualiser le flux d'inspection, mais la vision produit cible est celle d'une API professionnelle de controle douanier, capable de compter les marchandises observees, comparer la realite au manifeste et produire une trace d'audit robuste afin de reduire la fraude, les omissions et les opportunites de corruption operationnelle.

## Vision produit

Le produit n'est pas pense comme un simple tableau de bord IA. Il est pense comme un socle de controle visuel et de tracabilite decisionnelle pour la douane.

Geeska Customs AI doit permettre de :

- compter automatiquement des cartons, colis, palettes et autres unites logistiques visibles
- comparer les quantites detectees aux quantites declarees dans le manifeste
- signaler les marchandises manquantes, inattendues ou incoherentes
- produire une preuve visuelle et analytique horodatee
- reduire la part de discretion manuelle dans le controle physique
- standardiser les inspections entre sites, agents et corridors
- accelerer le passage des envois conformes
- concentrer l'attention des superviseurs sur les cas a risque
- fournir une piste d'audit numerique exploitable par la hierarchie, l'inspection interne ou l'Etat

## Objectif institutionnel

La finalite du produit est de contribuer a une douane plus transparente, plus rapide et plus traçable.

Dans ce cadre, la plateforme vise a :

- reduire les ecarts entre declaration et observation terrain
- limiter les possibilites de manipulation humaine non justifiee
- documenter toute inspection par une preuve image + resultat IA + decision
- rendre toute correction humaine visible, attribuable et historisee
- preparer une architecture souveraine pouvant etre deployee en API web, mobile ou poste de controle

## Proposition de valeur

- Inspection assistee : l'agent capture une image et obtient un comptage preliminaire des objets visibles.
- Comparaison manifeste/realite : le systeme confronte automatiquement les quantites attendues et detectees.
- Audit trace : chaque inspection peut etre historisee avec image, horodatage, resume IA, statut d'audit et rapports.
- Gouvernance : la future architecture API est pensee pour la supervision, la revue humaine et la piste d'audit.

## Perimetre actuel du prototype

Le depot actuel fournit une demonstration executable localement avec :

- une interface Streamlit en francais pour l'inspection live
- une premiere couche FastAPI pour exposer les services d'inspection
- un moteur de detection base sur Ultralytics YOLO
- une logique d'audit entre manifeste et detections
- des rapports Excel et PDF
- un historique SQLite
- une page d'evaluation du modele

Important :

- l'interface Streamlit est une couche de demonstration
- une premiere API FastAPI est maintenant presente dans le depot pour amorcer cette architecture
- le modele fourni par defaut est generique et ne suffit pas pour des classes douanieres metier comme cartons, palettes ou colis sans entrainement specifique

## Cas d'usage prioritaires

### Douane et inspection

- comparaison entre manifeste declare et cargaison visible
- comptage de colis, cartons ou palettes sur zone de controle
- inspection documentaire et visuelle des flux import/export
- priorisation des controles physiques sur les dossiers les plus risqués

### Ports, entrepots et corridors

- verification rapide de marchandises a l'arrivee ou au depart
- documentation d'une inspection sur quai, en entrepot ou en poste frontalier
- harmonisation des controles sur plusieurs points d'entree

### Supervision et gouvernance

- revue a posteriori d'une inspection sans dependre du seul agent present
- analyse des ecarts repetes par site, corridor, operateur ou type de marchandise
- production de preuves pour audit interne, controle hierarchique ou pilotage ministeriel

## Architecture cible

La cible n'est pas de rester sur une application monolithique Streamlit. La cible est la suivante :

```mermaid
flowchart LR
    A["Streamlit Demo / Mobile / Poste de controle"] --> B["FastAPI Inspection API"]
    B --> C["Service Detection Model"]
    B --> D["Service Audit & Risk Rules"]
    B --> E["Service Reports"]
    B --> F["Inspection Database"]
    B --> G["Audit Logs & Evidence Store"]
    C --> H["Custom YOLO Model / Future Vision Model"]
    D --> F
    E --> G
```

### Roles des composants

- Streamlit Demo : interface de demonstration, de test et de validation metier
- FastAPI Inspection API : point d'entree standardise pour upload, inference, comparaison et historique
- Service Detection Model : encapsule le modele de vision, son versioning et les regles d'inference
- Service Audit & Risk Rules : compare la declaration et la detection, calcule les ecarts et le score de risque
- Service Reports : genere PDF, Excel et exports d'audit
- Inspection Database : stocke inspections, utilisateurs, manifestes, decisions et statuts
- Audit Logs & Evidence Store : conserve images, hash, horodatages, rapports et traces de modifications

## Principes d'une API professionnelle et "intouchable"

Pour etre credible en environnement douanier, l'API cible doit respecter les principes suivants :

- authentification forte et gestion des roles
- trace de toute action utilisateur
- conservation de la version du modele utilise
- conservation du manifeste source
- horodatage de l'image capturee et de l'analyse
- interdiction des modifications silencieuses
- journalisation des validations et corrections humaines
- separation entre resultat IA, revue humaine et decision finale
- capacite d'audit et de supervision transverse

## Objectifs fonctionnels cibles de l'API

L'architecture cible devra a terme exposer des services comme :

- `POST /inspections` : creation d'une inspection
- `POST /inspections/{id}/image` : upload d'image ou de photo terrain
- `POST /inspections/{id}/analyze` : detection et comptage des objets
- `POST /inspections/{id}/compare` : comparaison manifeste / realite detectee
- `POST /inspections/{id}/validate` : validation humaine de l'inspection
- `GET /inspections/{id}` : consultation complete d'un dossier
- `GET /inspections` : historique filtrable
- `GET /inspections/{id}/reports` : recuperation des rapports
- `GET /audit-logs` : consultation des traces d'audit

## Choix modele IA

Le prototype utilise actuellement un modele Ultralytics generique afin de demonstrer le pipeline technique.

Cependant, pour atteindre l'objectif douanier reel, il faudra un modele entrainé sur des classes metier telles que :

- carton
- palette
- colis
- sac de fret
- lot
- conteneur partiel
- unite declaree specifique

Le sujet critique n'est donc pas seulement `YOLOv8` ou `YOLOv10`. Le sujet critique est :

- la qualite du jeu de donnees
- la definition des classes douanieres
- la calibration metier des seuils
- la reproductibilite des analyses

## Stack actuelle

- Python 3.11+
- Streamlit
- Ultralytics YOLO
- OpenCV
- Pillow
- Pandas
- OpenPyXL
- ReportLab
- SQLite
- pytest

## Runtime local recommande sur cette machine

Le runtime stable valide localement pour ce depot est :

- `C:\gcai-py312`

Utilisation directe :

```powershell
C:\gcai-py312\python.exe -m pytest tests -p no:cacheprovider
C:\gcai-py312\python.exe -m streamlit run app/main.py
```

Ou avec les scripts fournis :

```powershell
powershell -ExecutionPolicy Bypass -File .\run_tests.ps1
powershell -ExecutionPolicy Bypass -File .\run_app.ps1
```

## Installation

### Option 1

Utiliser le runtime deja prepare :

```powershell
conda activate C:\gcai-py312
```

### Option 2

Installation manuelle dans un environnement Python compatible :

```powershell
pip install -r requirements.txt
```

## Lancement

```powershell
C:\gcai-py312\python.exe -m streamlit run app/main.py
```

### API FastAPI

```powershell
C:\gcai-py312\python.exe -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --reload
```

ou

```powershell
powershell -ExecutionPolicy Bypass -File .\run_api.ps1
```

## Tests

```powershell
C:\gcai-py312\python.exe -m pytest tests -p no:cacheprovider
```

## Structure du projet

```text
geeska-customs-ai/
|-- .github/workflows/ci.yml
|-- app/
|   |-- main.py
|   |-- pages/
|   |-- services/
|   |-- utils/
|   `-- assets/
|-- data/
|-- docs/
|-- models/
|-- tests/
|-- requirements.txt
|-- run_app.ps1
|-- run_api.ps1
|-- run_tests.ps1
`-- sample.env
```

## Fichiers de reference

- Vision et architecture cible : [docs/target_architecture.md](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\docs\target_architecture.md)
- Dashboard de demonstration : [app/pages/1_Dashboard.py](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\app\pages\1_Dashboard.py)
- API FastAPI : [app/api/main.py](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\app\api\main.py)
- Routes API : [app/api/routes.py](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\app\api\routes.py)
- Historique local : [app/pages/2_Historique.py](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\app\pages\2_Historique.py)
- Evaluation du modele : [app/pages/3_Evaluation_du_modele.py](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\app\pages\3_Evaluation_du_modele.py)
- Detection : [app/services/detector.py](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\app\services\detector.py)
- Audit : [app/services/audit_service.py](C:\Users\Hamze Med\Documents\GitHub\Geeska-Customs-AI\app\services\audit_service.py)

## Roadmap cible

- entrainement d'un modele douanier specialise cartons / palettes / colis
- extraction structuree de manifestes et documents logistiques
- API FastAPI d'inspection et de supervision
- controle d'acces par roles et journalisation complete
- stockage objet pour les preuves visuelles et les rapports
- base PostgreSQL pour industrialisation
- tableau de supervision multi-sites
- application mobile terrain

## Positionnement final

Geeska Customs AI doit etre presente comme :

> un prototype de plateforme d'API d'inspection douaniere visuelle, tracee et auditable, destinee a comparer la marchandise observee a la marchandise declaree afin de renforcer la transparence, reduire les ecarts et diminuer les opportunites de corruption operationnelle.
