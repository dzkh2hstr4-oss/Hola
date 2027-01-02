#!/bin/bash
# Render completo del episodio (se puede relanzar: salta los fotogramas ya hechos)
# Uso: PY=python_con_bpy ./render.sh CARPETA
cd "$(dirname "$0")"
for i in 0 1; do "${PY:-python3}" ep01.py "$1" --parte $i/2 --w "${W:-576}" --spp "${SPP:-12}" --hilos 2 > "$1.$i.log" 2>&1 & done; wait
