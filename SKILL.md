---
name: hsil
description: "Registra aprendizajes de sesión, prepara una plantilla de propuestas y recupera contexto local."
version: 0.2.0
author: Hermes (custom)
category: productivity
metadata:
  hermes:
    tags: [hsil, aprendizaje, productividad]
---

# Hermes Self-Improving Loop

Desde la raíz del repositorio, activa el entorno de Python descrito en el [README](README.md).

1. Resume la sesión en un archivo JSON con listas de cadenas para `wins`, `losses` y `patterns`, y una cadena para `feature_request`.
2. Ejecuta `python scripts/capture.py --input sesion.json` para añadir la entrada al registro y a la nota Markdown diaria.
3. Antes de ejecutar `python scripts/analyze.py`, conserva las propuestas que quieras mantener. El script reemplaza el YAML con una plantilla de ejemplo si encuentra entradas.
4. Revisa el YAML y el valor de `hsil.auto_apply_skills` antes de usar `python scripts/generate.py`. Si la opción está activa, se pueden aplicar propuestas reales. Las marcadas con `example: true` solo se muestran.
5. Usa `python scripts/recall.py --query "tema" --top 3` y selecciona el contexto que quieras incorporar a la sesión.

La ejecución es manual. Consulta el README para conocer las rutas, las dependencias y el alcance de cada comando.
