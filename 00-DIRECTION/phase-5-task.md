# Mandat phase 5 : vidéo pour débutant

## Cibles
- `docs/video/script.md`, `docs/video/montage.py`, `docs/video/fabriquer.sh`, `preuves/phase-5/`.

## Critères binaires de PASS
1. `docs/video/fabriquer.sh tout` sort `PASS` et écrit `preuves/phase-5/controles.json` avec verdict PASS (9 scènes, 180 à 600 s, H.264 1920x1080, sous-titres).
2. Gemini 4 Néon (via agy) rend CONFORME sur la vidéo, 3 tours au plus ; ses verdicts sont gardés dans `preuves/phase-5/gemini-tour-N.md`.
3. Aucun tiret cadratin dans le script ; chiffres conformes aux verdicts.
