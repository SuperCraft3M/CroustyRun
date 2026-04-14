# CroustyRun

Platformer code en Python dont le but est de recuperer des dechets afin de depolluer l'environnement, avec une histoire narrative permettant de sensibiliser sur l'environnement.

[Lien Notion](https://www.notion.so/LES-BOSS-TEAM-1C-Crousty-Run-2f7b9d5be1198141975ad0c92803f32b)

## Caracteristiques Ecologiques
- **Concept de jeu base sur la depollution** : La mecanique principale consiste a ramasser des dechets pour nettoyer l'environnement a travers differents niveaux.
- **Evolution visuelle** : Les arriere-plans des niveaux montrent l'impact de la pollution (decors pollues, a moitie pollues, ou propres), permettant au joueur de visualiser l'effet de la depollution.
- **Histoire narrative de sensibilisation** : Des cinematiques (cutscenes) entre les niveaux accompagnent la progression et renforcent le message ecologique.
- **Suivi des emissions carbone** : Utilisation de la bibliotheque `codecarbon` (en mode developpement) pour tracker et mesurer l'empreinte carbone et les emissions de CO2 liees a l'execution du jeu.
- **Elements de jeu thematiques** : Les decors, les objets speciaux et les ennemis refletent les enjeux environnementaux (usines, poubelles, environnement naturel).

## Commande de build :
```bash
python -m nuitka --standalone --onefile `
--include-data-dir=assets=assets `
--include-package=pymysql `
--include-package-data=certifi `
--windows-disable-console `
--output-dir=build_final `
src/main.py
```
