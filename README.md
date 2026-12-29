# hermes-hsil-loop

Hermes Self-Improving Loop (HSIL) reúne cuatro scripts de Python para registrar lo aprendido en una sesión y recuperar contexto para la siguiente. Los datos se guardan en archivos locales. Puedes ejecutar el flujo de ejemplo sin una instalación de Hermes.

El análisis prepara una plantilla fija para revisión manual. El proyecto no consulta un LLM, sincroniza con Notion, programa tareas ni inserta contexto en un agente automáticamente.

## Instalación

Entorno verificado en Linux con Bash, Python 3.10.12 y PyYAML 6.0.5. Necesitas Git, Python 3 con `venv` y `pip`. Los scripts de análisis y generación usan PyYAML.

```bash
git clone https://github.com/MoisesRAlvarez/hermes-hsil-loop.git
cd hermes-hsil-loop
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Ejemplo reproducible

Ejecuta este bloque desde la raíz con el entorno activo. El subproceso usa un directorio temporal como carpeta personal para aislar el ejemplo de tus datos. La primera línea de salida indica dónde consultar los archivos.

```bash
(
  set -e
  export HOME="$(mktemp -d)"
  cat > "$HOME/sesion.json" <<'JSON'
{
  "timestamp": "2026-05-09T18:30:00",
  "wins": ["Corregí la consulta SQL"],
  "losses": ["Faltaba un índice"],
  "patterns": ["Revisar el plan de ejecución"],
  "feature_request": "Guardar consultas frecuentes"
}
JSON
  python scripts/capture.py --input "$HOME/sesion.json"
  python scripts/analyze.py --limit 10
  python scripts/generate.py
  python scripts/recall.py --query "consulta SQL" --top 1
)
```

La generación muestra `Ejemplo (new_skill): <Título de la skill propuesta>`. La consulta devuelve este fragmento de contexto.

```text
## Aprendizaje 1 (timestamp: 2026-05-09T18:30:00)
**Wins:**
- Corregí la consulta SQL
**Losses:**
- Faltaba un índice
```

## Uso con tus sesiones

Las rutas con `~` parten del directorio personal del usuario que ejecuta los scripts.

| Script | Comportamiento |
| --- | --- |
| `capture.py` | Añade una línea a `~/.hermes/hsil/log.jsonl` y una copia a `~/obsidian/hsil/AAAA-MM-DD.md` según la fecha local de captura. Escribe Markdown directamente en disco. |
| `analyze.py` | Ordena las entradas por `timestamp` descendente y guarda las 20 más recientes (o `--limit N`) en `source_entries`, junto con una propuesta de ejemplo. Si hay entradas, **sobrescribe** `~/.hermes/hsil/proposals.yaml`. Usa `--output RUTA` para escribir en otro archivo. |
| `generate.py` | Lee exclusivamente `~/.hermes/hsil/proposals.yaml`. Sin ese archivo termina con código 1. Muestra las propuestas de ejemplo incluso si la aplicación automática está activa. |
| `recall.py` | Considera las últimas 20 entradas (`--limit`) y muestra hasta 5 (`--top`). Cada término de `--query` que aparece como subcadena suma un punto, sin distinguir mayúsculas. Puede mostrar entradas con cero coincidencias. Sin consulta usa el orden temporal. |

Para capturar una sesión, pasa un objeto JSON con `--input RUTA`. Los campos son opcionales. Usa listas de textos para `wins`, `losses` y `patterns`, texto para `feature_request` y una fecha ISO 8601 para `timestamp`. Conviene mantener el mismo formato y zona horaria porque el orden es lexicográfico. Si omites la fecha, se usa la hora local. Sin `--input` se registra una entrada vacía con fecha.

### Aplicación de propuestas

Por defecto, `generate.py` muestra una vista previa. La opción `--auto` o el valor booleano `hsil.auto_apply_skills: true` en `~/.hermes/config.yaml` habilitan la aplicación. Revisa primero el YAML de propuestas. Las entradas con `example: true` siempre se omiten al aplicar cambios.

- `config_change` reemplaza las claves de primer nivel indicadas en `suggested_config` y reescribe el YAML de configuración. En Linux, ejecuta el comando como propietario del archivo y con permiso de escritura en el directorio. Si el sistema impide conservar el propietario, el grupo o los permisos, se cancela el reemplazo.
- `new_skill` requiere la función externa `hermes_tools.skill_manage`. Esta integración queda fuera de la instalación y las pruebas locales.
- `edit_skill` solo imprime un aviso.

## Pruebas

Con el entorno activo, ejecuta la suite desde la raíz. Cada prueba utiliza un directorio personal temporal.

```bash
python -m unittest discover -s tests -v
```

## Estructura

- [scripts/](scripts/) contiene los cuatro comandos de Python.
- [tests/test_cli.py](tests/test_cli.py) verifica el flujo local, la aplicación explícita, el historial vacío y la validación de entradas.
- [requirements.txt](requirements.txt) declara la dependencia de PyYAML.
- [SKILL.md](SKILL.md) describe el procedimiento manual para un agente.
- [CHANGELOG.md](CHANGELOG.md) recoge el historial de cambios.
- [LICENSE](LICENSE) contiene la licencia MIT.
