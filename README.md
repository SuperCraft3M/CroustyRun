# CroustyRun

Platformer codé en Python dont le but est de récupérer des déchets afin de dépolluer l’environnement, avec une histoire narrative permettant de sensibiliser sur l’environnement

[Lien Notion](https://www.notion.so/LES-BOSS-TEAM-1C-Crousty-Run-2f7b9d5be1198141975ad0c92803f32b)


Commande de build :
```bash
python -m nuitka --standalone --onefile `
--include-data-dir=assets=assets `
--include-package=pymysql `
--include-package-data=certifi `
--windows-disable-console `
--output-dir=build_final `
src/main.py
```
