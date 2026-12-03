python -m nuitka --standalone --onefile `
--include-data-dir=assets=assets `
--include-package=pymysql `
--include-package-data=certifi `
--windows-disable-console `
--output-dir=build_final `
src/main.py