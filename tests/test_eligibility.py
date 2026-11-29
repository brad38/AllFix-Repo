"""Regression checks for admission, archived candidates, and immutable dates."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from eligibility_rules import validate_assessment, validate_registers
from validate_catalog import (
    validate_addition_history, validate_archival_history, validate_repository_associations,
)


def reviewed():
    return {"project_id": "port", "classification": "functional_with_limitations",
            "eligible": True, "last_verified_local": "2026-11-27",
            "gameplay_evidence": [{"url": "https://example.org/issues/12",
                "kind": "user_gameplay_report",
                "observed": "Relato de uma corrida concluída com controles e resultado final."}],
            "official_repository": "https://example.org/port",
            "official_install_method": "Executar o launcher oficial e selecionar a mídia original verificada.",
            "provenance_review": "official_source_and_distribution",
            "reason": "Relato específico de partida comprova interação além da tela inicial.",
            "limitations": ["Sem teste local GetAll."]}


class AdmissionTests(unittest.TestCase):
    def test_backfill_missing_release_date_then_preserve_it(self):
        previous = {"games": [{"id": "game", "added_at": "2026-11-22"}]}
        dated = copy.deepcopy(previous)
        dated["games"][0]["release_date"] = "1998-11-21"
        validate_addition_history(dated, previous)
        previous["games"][0]["release_date"] = None
        validate_addition_history(dated, previous)
        with self.assertRaisesRegex(ValueError, "preserve a data de lançamento"):
            validate_addition_history(previous, dated)

    def test_build_readme_release_and_fixture_are_not_gameplay(self):
        for kind in ("readme", "release_exists", "build_success", "title_screen", "synthetic_test"):
            record = reviewed()
            record["gameplay_evidence"][0]["kind"] = kind
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "alone cannot prove"):
                validate_assessment("port", record, active=True)

    def test_functional_upstream_can_remain_without_getall_boot(self):
        record = reviewed()
        record["classification"] = "functional_manual_install"
        record["getall_boot"] = "not_tested"
        validate_assessment("port", record, active=True)

    def test_upstream_completion_cannot_be_an_installation_requirement(self):
        record = reviewed()
        record["requires_allfix_game_changes"] = True
        with self.assertRaisesRegex(ValueError, "depends on AllFix game changes"):
            validate_assessment("port", record, active=True)

    def test_unproven_is_archived_with_reason_and_reentry_conditions(self):
        record = reviewed()
        record.update(classification="unproven", eligible=False,
                      reason="Somente a tela inicial pôde ser verificada.",
                      reinclusion_conditions=["Demonstração verificável de gameplay e instalação oficial."])
        validate_assessment("port", record, active=False)
        with self.assertRaisesRegex(ValueError, "active catalog"):
            validate_assessment("port", record, active=True)
        record.pop("reinclusion_conditions")
        with self.assertRaisesRegex(ValueError, "reinclusion"):
            validate_assessment("port", record, active=False)

    def test_official_provenance_required(self):
        record = reviewed()
        record["provenance_review"] = "unverified_mirror"
        with self.assertRaisesRegex(ValueError, "provenance"):
            validate_assessment("port", record, active=True)

    def test_official_repository_is_a_verifiable_https_source(self):
        for url in (None, "file:///tmp/port", "https://user@example.org/port"):
            record = reviewed()
            record["official_repository"] = url
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "official repository"):
                validate_assessment("port", record, active=True)

    def test_archive_cannot_leak_back_into_active_store(self):
        record = reviewed()
        catalog = {"games": [{"id": "game", "projects": [{"id": "port", "eligibility": {
            "classification": record["classification"], "reviewed_at": record["last_verified_local"]}}]}]}
        assessments = {"schema_version": 1, "projects": {"port": record}}
        archive = {"schema_version": 1, "projects": {}}
        validate_registers(catalog, assessments, archive)
        archive["projects"]["port"] = {"assessment": record}
        with self.assertRaisesRegex(ValueError, "still appears"):
            validate_registers(catalog, assessments, archive)


    def test_removed_project_must_have_complete_archive(self):
        original = {"games": [{"id": "game", "added_at": "2026-11-22",
            "release_date": "1998-11-21", "projects": [
                {"id": "port", "added_at": "2026-11-22", "name": "Original"}]}]}
        revised = {"games": []}
        archive = {"projects": {}}
        with self.assertRaisesRegex(ValueError, "missing from exclusion"):
            validate_archival_history(revised, archive, original)
        archive["projects"]["port"] = {
            "project": copy.deepcopy(original["games"][0]["projects"][0]),
            "game_id": "game",
            "game": {key: value for key, value in original["games"][0].items() if key != "projects"}}
        validate_archival_history(revised, archive, original)
        archive["projects"]["port"]["project"].pop("name")
        with self.assertRaisesRegex(ValueError, "complete excluded project"):
            validate_archival_history(revised, archive, original)

    def test_archive_can_preserve_both_public_and_development_snapshots(self):
        game = {"id": "game", "name": "Original game"}
        project = {"id": "port", "name": "Original port"}
        original = {"games": [{**game, "projects": [project]}]}
        revised = {"games": []}
        archive = {"projects": {"port": {
            "game_id": "game",
            "game": {**game, "release_date": "1998-11-21"},
            "project": {**project, "added_at": "2026-11-22"},
            "previous_public_snapshot": {"game": game, "project": project},
        }}}
        validate_archival_history(revised, archive, original)

        altered = copy.deepcopy(archive)
        altered["projects"]["port"]["previous_public_snapshot"]["project"]["name"] = "Changed"
        with self.assertRaisesRegex(ValueError, "complete excluded project"):
            validate_archival_history(revised, altered, original)
        with self.assertRaisesRegex(ValueError, "previous_public_snapshot"):
            validate_archival_history(revised, altered, revised, archive)

    def test_game_history_and_project_association_cannot_disappear(self):
        original = {"games": [{"id": "game", "release_date": "1998-11-21",
            "projects": [{"id": "port"}]}]}
        archive = {"projects": {"port": {"project": {"id": "port"},
            "game_id": "game", "game": {"id": "game"}}}}
        with self.assertRaisesRegex(ValueError, "complete excluded game"):
            validate_archival_history({"games": []}, archive, original)
        with self.assertRaisesRegex(ValueError, "association"):
            validate_archival_history({"games": [{"id": "different", "projects": [{"id": "port"}]}]},
                                       {"projects": {}}, original)


    def test_hookshot_edition_correction_preserves_project_history(self):
        project = {"id": "hookshot-zelda-oot-port", "added_at": "2026-11-23"}
        before = {"games": [{"id": "the-legend-of-zelda-ocarina-of-time", "projects": [project]}]}
        after = {"games": [{"id": "the-legend-of-zelda-ocarina-of-time-switch-2",
                            "added_at": project["added_at"], "projects": [copy.deepcopy(project)]}]}
        validate_archival_history(after, {"projects": {}}, before)
        validate_addition_history(after, before)
        after["games"][0]["projects"][0]["added_at"] = "2026-11-28"
        with self.assertRaisesRegex(ValueError, "data de inclusão"):
            validate_addition_history(after, before)

    def test_shared_launcher_can_provide_two_independent_games(self):
        psp = {
            ("god-of-war-chains-of-olympus", "gow-psp-recomp-chains-of-olympus"),
            ("god-of-war-ghost-of-sparta", "gow-psp-recomp-ghost-of-sparta"),
        }
        validate_repository_associations({"drummingbird1/gow-psp-recomp": psp})
        with self.assertRaisesRegex(ValueError, "repetido"):
            validate_repository_associations({"other/launcher": psp})
        with self.assertRaisesRegex(ValueError, "repetido"):
            validate_repository_associations({
                "drummingbird1/gow-psp-recomp": psp | {("third-game", "third-port")}
            })

    def test_existing_exclusion_cannot_be_dropped_or_reactivated_with_new_dates(self):
        previous = {"projects": {"port": {
            "game_id": "game", "project": {"id": "port", "added_at": "2026-11-22"},
            "game": {"id": "game", "added_at": "2026-11-22", "release_date": "1998-11-21"},
            "requirements": {"source": "preserved"}, "about": {"description": "preserved"}}}}
        empty = {"games": []}
        with self.assertRaisesRegex(ValueError, "previously excluded"):
            validate_archival_history(empty, {"projects": {}}, empty, previous)
        validate_archival_history(empty, copy.deepcopy(previous), empty, previous)
        reactivated = {"games": [{"id": "game", "added_at": "2026-11-22",
            "release_date": "1998-11-21", "projects": [
                {"id": "port", "added_at": "2026-11-22"}]}]}
        validate_archival_history(reactivated, {"projects": {}}, empty, previous)
        reactivated["games"][0]["projects"][0]["added_at"] = "2026-11-27"
        with self.assertRaisesRegex(ValueError, "original project inclusion"):
            validate_archival_history(reactivated, {"projects": {}}, empty, previous)

    def test_reinclusion_conditions_and_limitations_are_lists_of_text(self):
        record = reviewed()
        record.update(classification="unproven", eligible=False)
        for invalid in ("Publish gameplay", [], [""], [None]):
            record["reinclusion_conditions"] = invalid
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "reinclusion"):
                validate_assessment("port", record, active=False)
        record = reviewed()
        record["limitations"] = [None]
        with self.assertRaisesRegex(ValueError, "limitations"):
            validate_assessment("port", record, active=True)

    def test_removal_preserves_dates_for_retained_games_and_projects(self):
        original = {"games": [{"id": "game", "added_at": "2026-11-22",
            "release_date": "1998-11-21", "projects": [
                {"id": "port", "added_at": "2026-11-22"},
                {"id": "prototype", "added_at": "2026-11-23"}]}]}
        revised = copy.deepcopy(original)
        revised["games"][0]["projects"].pop()
        validate_addition_history(revised, original)
        revised["games"][0]["added_at"] = "2026-11-27"
        with self.assertRaisesRegex(ValueError, "inclusão"):
            validate_addition_history(revised, original)
        revised = copy.deepcopy(original)
        revised["games"][0]["release_date"] = "2026-11-27"
        with self.assertRaisesRegex(ValueError, "lançamento"):
            validate_addition_history(revised, original)


if __name__ == "__main__":
    unittest.main()
