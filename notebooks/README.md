# Notebooks

Un notebook par phase (`phase-0.ipynb` à `phase-6.ipynb`, avec `phase-3b.ipynb`) et le complet `process-assistant.ipynb`.
En local : `./install.sh`, puis `.venv/bin/pip install nbconvert ipykernel` et `.venv/bin/jupyter lab notebooks/` (ou `outils/executer_notebooks.sh` pour tout exécuter sans fenêtre).
Sur Colab : cliquez le badge en haut du notebook ; la première cellule clone le dépôt et installe ce qu'il faut.
Les phases 2, 3 et 6 demandent Ollama avec `bge-m3` (et un modèle de réponse pour la phase 3) ; sur Colab la première cellule les installe.
Ne modifiez pas le JSON à la main : changez `fabriquer_carnet.py`, puis `.venv/bin/python notebooks/fabriquer_carnet.py`.
