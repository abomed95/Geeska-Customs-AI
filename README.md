# Geeska Customs AI

Geeska Customs AI est un prototype professionnel d'inspection douaniere assistee par intelligence artificielle, concu pour les operations portuaires, frontieres terrestres et corridors logistiques regionaux autour de Djibouti.

L'application combine vision par ordinateur, audit douanier et generation de rapports afin d'aider les agents a comparer rapidement les marchandises observees avec les declarations attendues.

## Proposition de valeur

- Accelerer les inspections visuelles sur le terrain
- Renforcer la tracabilite des controles douaniers
- Produire des rapports standardises pour les superviseurs et decideurs
- Preparer une evolution future vers une API web, des applications mobiles et des integrations SI

## Fonctionnalites

- Upload d'image ou capture via camera Streamlit
- Detection et comptage d'objets avec YOLOv8
- Resume d'inspection avec classes, quantites et confiance moyenne
- Audit de conformite entre manifeste declare et detections observees
- Generation de rapports Excel et PDF
- Historique local des inspections via SQLite
- Interface Streamlit en francais, sobre et institutionnelle

## Stack technique

- Python 3.11+
- Streamlit
- Ultralytics YOLOv8
- OpenCV
- Pillow
- Pandas
- OpenPyXL
- ReportLab
- SQLite
- pytest

## Installation

1. Cloner le depot.
2. Creer un environnement virtuel Python 3.11+.
3. Installer les dependances:

```bash
pip install -r requirements.txt
```

4. Optionnel: placer un modele metier dans `models/` si vous souhaitez remplacer le modele par defaut.

## Lancement

```bash
streamlit run app/main.py
```

## Tests

```bash
pytest
```

## Structure du projet

```text
geeska-customs-ai/
├── .github/workflows/ci.yml
├── app/
├── data/sample_manifest.json
├── models/.gitkeep
├── tests/
├── requirements.txt
└── sample.env
```

## Cas d'usage

### Douane

- Controle de coherence entre la declaration et le contenu visible
- Aide a la priorisation des inspections a risque
- Constitution d'une piste d'audit numerique

### Port et logistique

- Verification rapide de palettes, cartons ou colis visibles
- Historisation des inspections sur flux import/export
- Standardisation de la production documentaire

### Decideurs publics

- Demonstration d'un outil souverain de modernisation douaniere
- Base de travail pour des pilotes inter-ministeriels ou portuaires
- Preparation d'une industrialisation orientee API et mobile

## Roadmap

- Support de modeles YOLO specialises par categorie de marchandises
- Connexion a un systeme de declaration douaniere
- Workflow de validation multi-acteurs
- Dashboard analytique multi-sites
- API FastAPI pour exposition des services IA et audit
- Application mobile terrain pour inspection en entrepot ou au port

## Notes d'architecture

- La logique metier est separee de la couche Streamlit
- Les services sont reutilisables dans une future API FastAPI
- SQLite sert de socle local pour la demonstration et peut etre remplace par PostgreSQL
