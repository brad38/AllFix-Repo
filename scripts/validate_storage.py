#!/usr/bin/env python3
"""Validate the published storage document against the schema and the catalog."""
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate_storage(document, catalog):
    from jsonschema import Draft202012Validator, FormatChecker

    schema = json.loads((ROOT / "schemas/storage-v1.schema.json").read_bytes())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(document)
    catalog_ids = {game["id"]: {project["id"]: project["source"]["url"] for project in game["projects"]}
                   for game in catalog["games"]}
    for game_id, record in document["games"].items():
        if game_id not in catalog_ids:
            raise ValueError(f"{game_id}: jogo ausente do catálogo")
        for project_id, project in record["projects"].items():
            if catalog_ids[game_id].get(project_id) != project["source_url"]:
                raise ValueError(f"{game_id}: projeto ausente do catálogo ou origem alterada: {project_id}")
        if not set(record["source_ids"]) <= document["sources"].keys():
            raise ValueError(f"{game_id}: referência de fonte ausente")
        datetime.date.fromisoformat(record.get("checked_at", document["checked_at"]))
        measures = [record.get(key) for key in ("media", "imported", "installed", "preparation")]
        for key, field in (("variants", "media"), ("options", "preparation"), ("components", "size")):
            items = record.get(key, [])
            if len({item["label"] for item in items}) != len(items):
                raise ValueError(f"{game_id}: rótulo repetido em {key}")
            for item in items:
                if not set(item.get("exclude_projects", [])) <= record["projects"].keys():
                    raise ValueError(f"{game_id}: variante com projeto desconhecido")
                measures.append(item[field])
        for qty in measures:
            if qty and "min_bytes" in qty and qty["min_bytes"] > qty["max_bytes"]:
                raise ValueError(f"{game_id}: intervalo invertido")


if __name__ == "__main__":
    storage = json.loads((ROOT / "storage.json").read_bytes())
    catalog = json.loads((ROOT / "catalog.json").read_bytes())
    validate_storage(storage, catalog)
    print(f"Armazenamento validado para {len(storage['games'])} jogos.")
