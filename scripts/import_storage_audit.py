#!/usr/bin/env python3
"""Import the 2026-11-28 storage audit without interpreting prose as exact bytes."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXACT = r"([\d.]+)\s+(?:bytes|B)\b"
CHECKED = "2026-11-28"
HEADERS = "|".join(map(re.escape, (
    "ID do catálogo", "Categoria no catálogo", "Mídia/medida", "Referência de tamanho",
    "Confiança", "Medida exata da representação descrita", "Valores de referência por variante/conteúdo",
    "Soma/limite inferior conhecido",
    "Fundamentação", "Observações", "Updates e extras", "Espaço de instalação/setup informado separadamente",
    "Variantes, componentes ou medidas complementares", "Projetos e receitas auditados", "Fontes",
)))
APPROX_MEDIA = {
    "the-legend-of-zelda-ocarina-of-time-switch-2": (23.8, "GB"),
    "the-legend-of-zelda-the-wind-waker-hd": (1.7, "GB"),
    "the-legend-of-zelda-breath-of-the-wild": (14.4, "GB"),
    "the-legend-of-zelda-tears-of-the-kingdom": (16.5, "GB"),
    "the-legend-of-zelda-link-s-awakening": (5.9, "GB"),
    "super-mario-odyssey": (5.6, "GB"),
    "donkey-kong-bananza": (9, "GB"),
    "mario-kart-world": (22.3, "GB"),
    "tony-hawk-s-project-8": (4.7, "GB"),
    "naruto-shippuden-ultimate-ninja-storm-generations": (6, "GB"),
    "god-of-war-iii-remastered": (40, "GB"),
    "the-last-guardian": (25, "GB"),
    "infamous-second-son": (33, "GB"),
}
PREPARATION = {
    "the-legend-of-zelda-ocarina-of-time-switch-2": (60, "GB"),
    "the-legend-of-zelda-breath-of-the-wild": (20, "GB"),
    "the-legend-of-zelda-tears-of-the-kingdom": (36, "GiB"),
    "the-legend-of-zelda-link-s-awakening": (12, "GB"),
    "super-mario-odyssey": (12, "GB"),
    "deadly-premonition": (6, "GB"),
    "peter-jackson-s-king-kong": (7, "GB"),
}
IMPORTED = {
    "mega-man-legends-rockman-dash": (2.5, "GB"),
    "peter-jackson-s-king-kong": (6.3, "GB"),
    "god-of-war-ii-hd": (6.5, "GB"),
}
INSTALLED = {"donkey-kong-bananza": (14, "GB")}
EDITION = {
    "blue-dragon": "EUA/Europa (inglês e francês)",
    "lost-odyssey": "EUA/Europa v3",
    "sonic-unleashed": "Europa, Media ID 77A0CF1B",
    "sonic-adventure": "PAL v1.003 (MK-5100050)",
    "super-mario-64": "EUA (.z64)",
    "star-fox-64": "EUA 1.0 ou 1.1",
    "naruto-clash-of-ninja-2": "EUA (GNUEDA)",
    "god-of-war-ii-hd": "Jogo completo v01.00",
    "donkey-kong-bananza": "1.0.0 ou 3.2.0",
    "mario-kart-world": "1.0.0 ou 1.8.0",
}
UPDATES = {
    "the-legend-of-zelda-ocarina-of-time-switch-2": ("Update v131072", "included_update", None),
    "the-legend-of-zelda-breath-of-the-wild": ("Update 1.9.0", "included_update", None),
    "the-legend-of-zelda-tears-of-the-kingdom": ("Update 1.1.0, 1.2.1 ou 1.4.3", "required_update", None),
    "spider-man-edge-of-time": ("Title Update STFS", "required_update", None),
    "the-last-guardian": ("Update 01.03", "included_update", None),
    "infamous-second-son": ("Update 1.07", "included_update", (6.4, "GB")),
    "forza-horizon": ("Title Update 4", "optional_update", None),
    "mario-kart-world": ("Update 1.8.0", "included_update", None),
}
SELECTIONS = {
    "pikmin-pikmin-2", "earthbound-mother-2", "golden-sun-golden-sun-the-lost-age",
    "jak-and-daxter-1-2-e-3", "shadow-of-rome", "wipeout", "driver-2", "silent-hill",
    "vandal-hearts", "bloody-roar-ii", "tomb-raider-i-v", "gran-turismo-4", "gran-turismo-5",
    "god-of-war-ascension", "grand-theft-auto-liberty-city-stories-vice-city-stories",
    "lost-odyssey", "dragon-ball-z-budokai-3-hd", "peter-jackson-s-king-kong",
}


def paragraph(text, field):
    match = re.search(rf"^{re.escape(field)}: (.*(?:\n(?!(?:{HEADERS}):|\s*\n|  • ).+)*)", text, re.M)
    return " ".join(match[1].split()) if match else ""


def integer(value):
    return int(value.replace(".", ""))


def approximate(value, unit):
    return {"value": value, "unit": unit, "approximate": True}


def reference_size(line):
    if match := re.search(EXACT, line):
        return {"bytes": integer(match[1])}
    if match := re.search(r"valor nominal: ([\d,]+) (KiB|MiB|GiB|KB|MB|GB)", line):
        return approximate(float(match[1].replace(",", ".")), match[2])
    return None


def import_audit(text, catalog):
    source_blocks = re.split(r"^\[(F\d{3})\] ", text, flags=re.M)
    sources = {}
    for identifier, block in zip(source_blocks[1::2], source_blocks[2::2], strict=True):
        lines = block.splitlines()
        entry = {"title": lines[0]}
        if match := re.search(r"^https://\S+", block, re.M):
            entry["url"] = match[0]
        sources[identifier] = entry
    by_game = {item["id"]: {p["id"]: p["source"]["url"] for p in item["projects"]} for item in catalog["games"]}
    games = {}
    for section in re.split(r"^\d{3}\. ", source_blocks[0], flags=re.M)[1:]:
        game_id = paragraph(section, "ID do catálogo")
        if not game_id or game_id not in by_game:
            raise ValueError(f"ID ausente do catálogo: {game_id}")
        confidence = {"ALTA": "high", "MÉDIA": "medium", "BAIXA": "low",
                      "SEM CONFIRMAÇÃO": "unknown"}[paragraph(section, "Confiança")]
        game = {
            "format": paragraph(section, "Mídia/medida"),
            "confidence": confidence,
            "reference": paragraph(section, "Referência de tamanho"),
            "notes": paragraph(section, "Observações"),
            "updates_note": paragraph(section, "Updates e extras"),
            "source_ids": re.findall(r"\bF\d{3}\b", paragraph(section, "Fontes")),
            "projects": {},
        }
        project_section = section.partition("Projetos e receitas auditados:")[2].partition("\nFontes:")[0]
        for project, tag in re.findall(r"^  • .* \(([a-z0-9-]+)\): (.*?)\s*\[", project_section, re.M):
            if project in by_game[game_id]:
                game["projects"].setdefault(project, {
                    "source_url": by_game[game_id][project], "tags": [],
                })["tags"].append(tag)
        if game["projects"].keys() != by_game[game_id].keys():
            raise ValueError(f"Projetos divergentes para {game_id}: {by_game[game_id].keys() - game['projects'].keys()}")

        exact = reference_size(paragraph(section, "Medida exata da representação descrita"))
        if exact:
            game["media"] = exact
        if minimum := reference_size(paragraph(section, "Soma/limite inferior conhecido")):
            game["media"] = minimum | {"minimum": True}
        if match := re.match(r"([\d.]+) a ([\d.]+) bytes", paragraph(section, "Valores de referência por variante/conteúdo")):
            game["media"] = {"min_bytes": integer(match[1]), "max_bytes": integer(match[2])}
        for field, values in (("media", APPROX_MEDIA), ("preparation", PREPARATION),
                              ("imported", IMPORTED), ("installed", INSTALLED)):
            if game_id in values:
                game[field] = approximate(*values[game_id])
        if game_id in {"the-legend-of-zelda-breath-of-the-wild", "the-legend-of-zelda-tears-of-the-kingdom",
                       "the-legend-of-zelda-link-s-awakening", "super-mario-odyssey",
                       "donkey-kong-bananza", "mario-kart-world"}:
            game["media"]["retail_reference"] = True
        if game_id in EDITION:
            game["edition"] = EDITION[game_id]
        if game_id in UPDATES:
            label, kind, size = UPDATES[game_id]
            game["components"] = [{"label": label, "kind": kind,
                                   "size": approximate(*size) if size else None}]
        if game_id == "the-simpsons-game":
            game["installed"] = approximate(5, "GB")
        if game_id == "peter-jackson-s-king-kong":
            game["media"] = {"bytes": 7_834_892_288}

        variant_text = section.partition("Variantes, componentes ou medidas complementares:\n")[2]
        variant_text = variant_text.partition("\nProjetos e receitas auditados:")[0]
        pieces = re.split(r"^  • ", variant_text, flags=re.M)[1:]
        for piece in pieces:
            line = " ".join(piece.split())
            label, _, description = line.partition(" — ")
            size = reference_size(description)
            if label.startswith(("Armazenamento exigido", "Espaço livre", "Espaço pós-extração", "Port + jogo")):
                if size and "com DLC" not in label:
                    game.setdefault("preparation", size)
                continue
            if "opciona" in label:
                game.setdefault("components", []).append({
                    "label": label, "kind": "optional_update" if "TU " in label else "optional_content",
                    "size": size,
                })
            elif label.startswith(("ISO +", "Jogo +", "default.xexp")):
                if size and label.startswith("default.xexp"):
                    game.setdefault("components", []).append({"label": label, "kind": "update_alternative", "size": size})
                if size and not label.startswith("default.xexp") and exact:
                    game.setdefault("components", []).append({
                        "label": label.split(" + ", 1)[1], "kind": "required_update",
                        "size": {"bytes": size["bytes"] - exact["bytes"]},
                    })
            elif game_id in SELECTIONS:
                if game_id == "dragon-ball-z-budokai-3-hd" and size:
                    size["minimum"] = True
                game.setdefault("variants", []).append({"label": label, "media": size})
            elif size and game_id != "sonic-adventure":
                game.setdefault("components", []).append({"label": label, "kind": "media_part", "size": size})

        if game_id == "sonic-unleashed":
            game["preparation"] = approximate(6, "GiB")
            game["options"] = [{"label": "Com DLC", "preparation": approximate(10, "GiB")}]
        if game_id == "ssx-2012":
            game["components"].extend(
                {"label": label, "kind": "optional_content", "size": approximate(mb, "MB")}
                for label, mb in (("Mount Eddie", 250), ("Presell Pack", 9), ("Japan Range", 9))
            )
        if game_id == "peter-jackson-s-king-kong":
            game["variants"].append({"label": "Pasta de dados", "media": game["imported"]})
            game["media"] = {"min_bytes": 6_300_000_000, "max_bytes": 7_834_892_288, "approximate": True}
        if game_id == "god-of-war-ascension":
            game["variants"][-1]["exclude_projects"] = ["gow-ascension-recomp"]
            game["variants"].append({"label": "Pasta extraída", "media": None})
            game["components"] = [{"label": "Update 1.04", "kind": "required_update", "size": None,
                                   "exclude_projects": ["gow-ascension-recomp"]}]
        if game_id == "lost-odyssey":
            game["variants"].append({"label": "Campanha completa (4 discos)", "media": exact})
        if game_id in {"lost-odyssey", "wipeout", "vandal-hearts",
                       "grand-theft-auto-liberty-city-stories-vice-city-stories",
                       "jak-and-daxter-1-2-e-3", "dragon-ball-z-budokai-3-hd"}:
            sizes = [v["media"]["bytes"] for v in game["variants"] if v["media"]]
            value = {"min_bytes": min(sizes), "max_bytes": max(sizes)}
            if game_id == "dragon-ball-z-budokai-3-hd":
                value["minimum"] = True
            game["media"] = value
        if game_id == "blue-dragon":
            game["components"] = [{"label": f"Disco {disc}", "kind": "media_part",
                                   "size": {"bytes": exact["bytes"] // 3}} for disc in range(1, 4)]
        if game_id == "donkey-kong-bananza":
            game["variants"] = [{"label": f"{fmt} • revisão {revision}", "media": None}
                                for revision in ("1.0.0", "3.2.0") for fmt in ("NUP", "ExeFS + RomFS")]
        if game_id in games:
            raise ValueError(f"ID duplicado: {game_id}")
        games[game_id] = game
    if set(games) != set(by_game):
        raise ValueError(f"Jogos sem registro: {by_game.keys() - games.keys()}")
    used = {source for game in games.values() for source in game["source_ids"]}
    return {"schema_version": 1, "checked_at": CHECKED, "sources": {key: sources[key] for key in sorted(used)},
            "games": games}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    output = ROOT / "storage.json"
    if output.exists():
        parser.error("storage.json já existe. Preserve os registros existentes ao revisar as fontes.")
    catalog = json.loads((ROOT / "catalog.json").read_bytes())
    data = import_audit(args.report.read_text(encoding="utf-8-sig"), catalog)
    output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
