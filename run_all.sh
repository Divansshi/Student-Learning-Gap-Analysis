#!/bin/sh
set -e
cd "$(dirname "$0")"
python -m pytest -q -p no:cacheprovider tests
python src/check_labels_on_simulation.py
python src/simulated_dashboard.py
python tableau/build_simulated_workbook.py
python src/load_eedi.py
python src/who.py
python src/why.py
python tableau/build_workbook.py
