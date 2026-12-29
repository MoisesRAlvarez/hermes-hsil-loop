#!/usr/bin/env python3
"""
Script de generación HSIL.
Revisa propuestas y permite aplicar cambios explícitamente habilitados.
"""

import os
import stat
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml

# ----------------------------------------------------------------------
HSIL_DIR = Path.home() / ".hermes" / "hsil"
CONFIG_FILE = HSIL_DIR.parent / "config.yaml"
PROPOSAL_FILE = HSIL_DIR / "proposals.yaml"
# ----------------------------------------------------------------------


def _load_config():
    """Leer la configuración de Hermes para verificar el flag auto_apply_skills."""
    try:
        cfg = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, yaml.YAMLError) as exc:
        sys.exit(f"Error leyendo la configuración: {exc}")
    if cfg is None:
        return {}
    if not isinstance(cfg, dict):
        sys.exit("La configuración debe ser un mapa YAML.")
    return cfg


def _apply_new_skill(prop):
    """Solicitar la creación de una skill a hermes_tools."""

    title = prop.get("title", "Skill sin título")
    skill_name = (
        title.lower()
        .replace(" ", "-")
        .replace("/", "-")
        .replace("_", "-")
    )
    skill_content = f"""---
name: {skill_name}
description: \"{prop.get('description', 'Skill generada automáticamente por HSIL')}\"
version: 0.1.0
author: Hermes (auto-generado)
category: custom
---

# {title}

{prop.get('description', '')}

## Uso

<!-- Agrega instrucciones de uso aquí -->
"""

    try:
        from hermes_tools import skill_manage

        skill_manage(
            action="create",
            name=skill_name,
            content=skill_content,
        )
        print(f"✅ Skill creada: {skill_name}")
    except Exception as e:
        sys.exit(f"No se pudo crear la skill {skill_name}: {e}")


def _apply_edit_skill(prop):
    """Marcador de posición para editar una skill existente."""
    print("ℹ️ Las propuestas de edición de skill aún no son totalmente automáticas.")
    print(f"   Propuesta: {prop.get('title')}")


def _copy_permissions(target, temporary):
    """Conservar los permisos antes de sustituir una configuración existente."""
    original = target.stat()
    if hasattr(os, "chown"):
        os.chown(temporary, original.st_uid, original.st_gid)
    if sys.platform.startswith("linux"):
        # El temporal puede heredar una ACL distinta de la del archivo original.
        acl = "system.posix_acl_access"
        if acl in os.listxattr(target):
            os.setxattr(temporary, acl, os.getxattr(target, acl))
        elif acl in os.listxattr(temporary):
            os.removexattr(temporary, acl)
    temporary.chmod(stat.S_IMODE(original.st_mode))


def _apply_config_change(prop):
    """Aplicar un cambio simple de configuración a config.yaml."""
    changes = prop.get("suggested_config", {})
    if not isinstance(changes, dict) or not changes:
        print("ℹ️ No hay cambios de configuración para aplicar.")
        return

    cfg = _load_config()
    cfg.update(changes)
    target = CONFIG_FILE.resolve()
    temporary = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=target.parent, delete=False
        ) as stream:
            temporary = Path(stream.name)
            yaml.safe_dump(cfg, stream, allow_unicode=True)
        if target.exists():
            _copy_permissions(target, temporary)
        temporary.replace(target)
    except OSError as exc:
        sys.exit(f"Error guardando la configuración: {exc}")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print("Configuración actualizada.")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Generar skills/config desde propuestas HSIL.")
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Aplicar propuestas aunque hsil.auto_apply_skills esté desactivado.",
    )
    args = parser.parse_args()

    cfg = _load_config()
    hsil = cfg.get("hsil")
    auto_apply = args.auto or (
        isinstance(hsil, dict) and hsil.get("auto_apply_skills") is True
    )

    if not PROPOSAL_FILE.exists():
        print("❌ No se encontró el archivo de propuestas. Ejecuta python scripts/analyze.py primero.")
        sys.exit(1)

    try:
        data = yaml.safe_load(PROPOSAL_FILE.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"❌ Error leyendo las propuestas: {e}")
        sys.exit(1)

    proposals = data.get("proposals") if isinstance(data, dict) else None
    if not isinstance(proposals, list) or not all(
        isinstance(p, dict) and isinstance(p.get("type"), str) for p in proposals
    ):
        parser.error("Se esperaba una lista proposals con un campo type por propuesta.")
    if not proposals:
        print("ℹ️ No hay propuestas en el archivo.")
        sys.exit(0)

    for prop in proposals:
        p_type = prop.get("type", "").lower()
        if prop.get("example") or not auto_apply:
            label = "Ejemplo" if prop.get("example") else "Vista previa"
            print(f"{label} ({p_type}): {prop.get('title', '')}")
            continue
        if p_type == "new_skill":
            _apply_new_skill(prop)
        elif p_type == "edit_skill":
            _apply_edit_skill(prop)
        elif p_type == "config_change":
            _apply_config_change(prop)
        else:
            print(f"⚠️ Tipo de propuesta desconocido: {p_type}")

    print("✅ Paso de generación completado.")


if __name__ == "__main__":
    main()
