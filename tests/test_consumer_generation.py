"""Exercise the released CLI at the consumer's authored and generated file boundaries."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from test_consumer_contract import (
    FAMILIES, PROJECT_CENTERS, ROOT, SQL_SERVER_PACKAGE, families, read_toml,
)

READMES = ("README.md", "profile/README.md")
REPLAY_INPUTS = {
    "resolved-config.json", "source-snapshot.json", "render-snapshot.json",
    "import-capture.json", "layout.json", "profile-state.json",
}

AUTHORED_DRIFT_DIAGNOSTIC = (
    "generation provenance authored inputs changed: configuration bytes differ from the recorded generation"
)


def read_json(path):
    """Read a generated JSON document without importing Sourcefield implementation code."""
    return json.loads(path.read_text(encoding="utf-8"))


def project_layout(state):
    """Select the project geometry that canonical prose changes must preserve."""
    return {node["id"]: ([node["x"], node["y"]], node["radius"], node["weight"])
            for node in state["nodes"] if node["kind"] == "project"}


@unittest.skipUnless(os.environ.get("SOURCEFIELD_INSTALLATION"), "Set SOURCEFIELD_INSTALLATION for released CLI tests")
class ReleasedGenerationTests(unittest.TestCase):
    """Generate only isolated fixtures using the externally installed CLI and runtime."""

    @classmethod
    def setUpClass(cls):
        """Require a complete installation when integration testing is explicitly enabled."""
        cls.installation = Path(os.environ["SOURCEFIELD_INSTALLATION"]).resolve()
        for relative in ("sourcefield", "runtime/runtime-manifest.json", "runtime/scene-renderer.js"):
            if not (cls.installation / relative).is_file():
                raise RuntimeError(f"Released Sourcefield installation is incomplete: {relative}")

    def setUp(self):
        """Copy consumer inputs and outputs; generation restores the untracked runtime files."""
        temporary = tempfile.TemporaryDirectory(prefix="doka-consumer-contract-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for relative in ("config", "assets", "docs"):
            ignore = shutil.ignore_patterns("pkg", "runtime-manifest.json") if relative == "docs" else None
            shutil.copytree(ROOT / relative, self.root / relative, ignore=ignore)

        for relative in (*READMES, ".sourcefield-owned.json"):
            destination = self.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, destination)

    def _command(self, *extra):
        """Run offline generation with explicit runtime, README destinations, and history preservation."""
        command = [
            str(self.installation / "sourcefield"), "generate",
            "--root", str(self.root), "--offline",
            "--fallback-snapshot", "assets/source-snapshot.json",
            "--runtime", str(self.installation / "runtime"),
            "--readme", READMES[0], "--readme", READMES[1], "--no-history", *extra,
        ]

        return subprocess.run(command, cwd=self.root, capture_output=True, text=True, timeout=45, check=False)

    def _generate(self, *extra):
        """Require successful fixture generation before reading its emitted artifacts."""
        result = self._command(*extra)
        self.assertEqual(result.returncode, 0, result.stderr)

        return read_json(self.root / "assets/profile-state.json")

    def _owned_outputs(self):
        """Capture managed output bytes and both authored README destinations for atomicity checks."""
        ownership = read_json(self.root / ".sourcefield-owned.json")
        paths = {*ownership["files"], *READMES, ".sourcefield-owned.json"}
        return {relative: (self.root / relative).read_bytes() for relative in sorted(paths)}

    def _history(self):
        """Capture the recorded history byte for byte."""
        return {path.name: path.read_bytes() for path in (self.root / "docs/history").iterdir() if path.is_file()}

    def _assert_generation_record(self):
        """Require the schema 2 record to bind current authored bytes and exactly six captured input roles."""
        record = read_json(self.root / "assets/generation-record.json")
        inputs = {name: hashlib.sha256((self.root / "assets" / name).read_bytes()).hexdigest()
                  for name in REPLAY_INPUTS}

        lock = read_json(ROOT / "sourcefield.lock.json")
        self.assertEqual(record["schema_version"], 2)
        self.assertEqual(record["generator_version"], lock["release"].removeprefix("v"))
        self.assertEqual(record["source_revision"], lock["source_commit"])
        self.assertEqual(record["inputs"], inputs)
        self.assertEqual(record["authored_config_sha256"],
                         hashlib.sha256((self.root / "config/profile.toml").read_bytes()).hexdigest())

        return record

    def _change_canonical_summary(self):
        """Edit one real organization project without changing the profile's presentation inputs."""
        path = self.root / "config/organization.toml"
        organization = read_toml(path)
        project = next(project for project in organization["projects"] if project["id"] == "mysql")
        summary = "Consumer contract canonical summary."
        path.write_text(path.read_text(encoding="utf-8").replace(
            f"summary = {json.dumps(project['summary'])}", f"summary = {json.dumps(summary)}", 1,
        ), encoding="utf-8")

        return summary

    def test_offline_regeneration_is_deterministic_and_preserves_history(self):
        """Repeated consumer generation preserves all retained states and managed output bytes."""
        # Arrange
        history = self._history()
        organization = read_toml(self.root / "config/organization.toml")
        owner = organization["organization"]
        self._generate()
        outputs = self._owned_outputs()

        # Act
        state = self._generate()

        # Assert
        self.assertEqual(self._owned_outputs(), outputs)
        self.assertEqual(self._history(), history)
        self.assertEqual(set(history), {"history.jsonl"})
        self.assertEqual({node["id"] for node in state["nodes"] if node["kind"] == "project"}, {
            f"project:{owner['id']}/{project['id']}" for project in organization["projects"]
        })
        self.assertTrue({
            f"package:{package['id']}" for family in families(organization).values()
            for package in family["known"] if not package.get("planned")
        }.issubset({node["id"] for node in state["nodes"] if node["kind"] == "package"}))
        self.assertEqual(state["profile"]["maintainer"], owner["maintainer"])
        self.assertEqual(state["profile"]["organization"], owner["id"])
        private = next(node for node in state["nodes"] if node["id"].endswith("/relational-lab"))
        self.assertIsNone(private["url"])
        for relative in READMES:
            readme = (self.root / relative).read_text(encoding="utf-8")
            self.assertIn(f"| {private['label']} | {private['summary']} |", readme)
            self.assertNotIn(f"[{private['label']}]", readme)

    def test_shorter_history_is_preserved(self):
        """Offline generation keeps a history with a single recorded state as it is."""
        # Arrange
        path = self.root / "docs/history/history.jsonl"
        path.write_bytes(path.read_bytes().splitlines(keepends=True)[0])
        # Adopt this deliberately shortened fixture once so its ownership matches the initial history.
        (self.root / ".sourcefield-owned.json").unlink()
        self._generate("--adopt-existing")
        history = self._history()

        # Act
        self._generate()

        # Assert
        self.assertEqual(self._history(), history)
        self.assertEqual(len(path.read_bytes().splitlines()), 1)

    def test_offline_preview_preserves_dated_source_and_records_distinct_effective_input(self):
        """Preview preserves the actual public Live capture while binding its separate undated rendering input."""
        # Arrange
        source_path = self.root / "assets/source-snapshot.json"
        source_bytes = source_path.read_bytes()
        captured = read_json(source_path)
        history = self._history()

        # Act
        state = self._generate()

        # Assert
        self.assertEqual(captured["mode"], "live")
        self.assertTrue(captured["fetched_at"])
        self.assertIsNone(captured["private_repository_count"])
        self.assertEqual(source_path.read_bytes(), source_bytes)
        current = read_json(source_path)
        self.assertEqual(current["fetched_at"], captured["fetched_at"])
        self.assertEqual(current["sources"], captured["sources"])
        render_path = self.root / "assets/render-snapshot.json"
        effective = read_json(render_path)
        self.assertEqual(effective["mode"], "preview")
        self.assertEqual(effective["fetched_at"], "")
        self.assertIsNone(effective["private_repository_count"])
        self.assertEqual(state["mode"], "preview")
        self.assertNotEqual(render_path.read_bytes(), source_bytes)
        self._assert_generation_record()
        self.assertEqual(self._history(), history)

    def test_locked_replay_preserves_dated_source_and_recorded_effective_preview(self):
        """Replay preserves raw source provenance and the exact already captured Preview without rewriting history."""
        # Arrange
        source_path = self.root / "assets/source-snapshot.json"
        source_bytes = source_path.read_bytes()
        captured = read_json(source_path)
        history = self._history()
        self._generate()
        render_path = self.root / "assets/render-snapshot.json"
        render_bytes = render_path.read_bytes()
        outputs = self._owned_outputs()

        # Act
        state = self._generate("--locked")

        # Assert
        self.assertEqual(source_path.read_bytes(), source_bytes)
        self.assertEqual(read_json(source_path)["fetched_at"], captured["fetched_at"])
        self.assertEqual(read_json(source_path)["mode"], captured["mode"])
        self.assertEqual(read_json(source_path)["sources"], captured["sources"])
        self.assertEqual(render_path.read_bytes(), render_bytes)
        self.assertEqual(read_json(render_path)["mode"], "preview")
        self.assertEqual(read_json(render_path)["fetched_at"], "")
        self.assertIsNone(read_json(render_path)["private_repository_count"])
        self.assertEqual(state["mode"], "preview")
        self._assert_generation_record()
        self.assertEqual(self._owned_outputs(), outputs)
        self.assertEqual(self._history(), history)

    def test_canonical_summary_reaches_state_and_both_readmes_without_moving_projects(self):
        """The local import is the active consumer source of project prose."""
        # Arrange
        original = self._generate()
        summary = self._change_canonical_summary()

        # Act
        state = self._generate()

        # Assert
        project = next(node for node in state["nodes"] if node["id"] == "project:doka-labs/mysql")
        self.assertEqual(project["summary"], summary)
        self.assertEqual(project_layout(state), project_layout(original))
        self.assertNotEqual(state["semantic_hash"], original["semantic_hash"])
        for relative in READMES:
            self.assertIn(summary, (self.root / relative).read_text(encoding="utf-8"))

    def test_generated_orbits_and_compact_provider_links_match_the_manifest(self):
        """The shared artwork and the two rows of compact families survive namespacing."""
        # Arrange
        centers = {f"project:doka-labs/{name}": point for name, point in PROJECT_CENTERS.items()}

        # Act
        state = self._generate()

        # Assert
        nodes = {node["id"]: node for node in state["nodes"]}
        hub = nodes["domain:doka-labs"]
        self.assertEqual(hub["icon"], "doka-labs/doka-hub")
        self.assertEqual(hub["repository_caption"], "7 public / 1 private repos")
        self.assertEqual([hub["x"], hub["y"], hub["radius"]], [900, 599, 95])
        self.assertEqual(project_layout(state), {key: (point, 68, 0.5) for key, point in centers.items()})
        for key in centers:
            self.assertEqual(nodes[key]["icon"], key.removeprefix("project:"))
            self.assertIn(nodes[key]["icon"], state["icons"])

        cards = [nodes[f"publication:doka-labs/{name}"] for name in FAMILIES]
        self.assertEqual([card["x"] for card in cards], [114, 684, 1254] * 2)
        self.assertEqual(len({card["y"] for card in cards[:3]}), 1)
        self.assertEqual(len({card["y"] for card in cards[3:]}), 1)
        self.assertLess(cards[0]["y"], cards[3]["y"])
        self.assertEqual(nodes[f"package:{SQL_SERVER_PACKAGE}"]["url"],
                         f"https://www.nuget.org/packages/{SQL_SERVER_PACKAGE}/")
        badges = nodes["publication:doka-labs/safe-migrations"]["family_info"]["badges"]
        self.assertEqual(next(item["package"] for item in badges if item["label"] == "SQL Server"),
                         SQL_SERVER_PACKAGE)

    def test_every_technology_has_one_name_and_an_official_page(self):
        """A misspelled technology would appear without a link or as a second entry."""
        # Act
        state = self._generate()

        # Assert
        technologies = [node for node in state["nodes"] if node["kind"] == "technology"]
        labels = [node["label"] for node in technologies]
        self.assertEqual(len(set(labels)), len(labels))
        for node in technologies:
            self.assertTrue((node["url"] or "").startswith("https://"), node["id"])

    def _set_release_fixture(self):
        """Supply fixed observations independent of the last scheduled refresh or future Scim releases."""
        path = self.root / "assets/source-snapshot.json"
        capture = read_json(path)
        organization = read_toml(self.root / "config/organization.toml")
        packages = {identifier: [item for item in family["known"] if not item.get("planned")]
                    for identifier, family in families(organization).items()}

        def line(family, major, targets):
            """Model one stable version shared by every member of this family."""
            versions = {item["id"].lower(): f"{major}.0.7" for item in packages[family]}

            return {"major": major, "frameworks": targets, "versions": versions}

        capture["packages"] = [
            {"owner": "doka-labs", "id": item["id"], "version": "1.0.7" if key == "tabular" else "11.0.7",
             "url": f"https://www.nuget.org/packages/{item['id']}/"}
            for key, members in packages.items() for item in members
        ]

        capture["release_lines"] = {
            "doka-labs/Doka.EntityFrameworkCore.MySql": [line("mysql", 11, [11]), line("mysql", 10, [10])],
            "doka-labs/Doka.Tabular": [line("tabular", 1, [10, 11])],
            "doka-labs/Doka.Scim": [line("scim", 10, [10])],
        }

        path.write_text(json.dumps(capture) + "\n", encoding="utf-8")
        # Only the disposable fixture owns these synthetic bytes. Never adopt a changed real capture.
        (self.root / ".sourcefield-owned.json").unlink()

    def test_distinct_majors_and_shared_targets_do_not_duplicate_packages(self):
        """Two MySql lines and one multi-target Tabular line keep the same package inventory."""
        # Arrange
        self._set_release_fixture()

        # Act
        state = self._generate("--adopt-existing")

        # Assert
        self.assertEqual(state["stats"]["package_count"], 31)
        for theme in ("dark", "light", "static"):
            svg = ET.parse(self.root / f"assets/sourcefield.{theme}.svg")
            links = {a.get("href") for a in svg.findall(".//{*}a")}
            self.assertIn("https://www.nuget.org/packages/Doka.EntityFrameworkCore.MySql/11.0.7/", links)
            self.assertIn("https://www.nuget.org/packages/Doka.EntityFrameworkCore.MySql/10.0.7/", links)
            self.assertIn("https://www.nuget.org/packages/Doka.Tabular/1.0.7/", links)
            targets = [text.text for text in svg.findall(".//{*}text[@data-part='framework']")]
            self.assertEqual(targets.count(".NET 10 / 11"), 1)

    def test_published_scim_keeps_its_nine_packages_and_registry_links(self):
        """A preview shows the released packages like a live refresh."""
        # Arrange
        self._set_release_fixture()

        # Act
        state = self._generate("--adopt-existing")

        # Assert
        self.assertEqual(sum("scim" in package["id"].lower() for package in state["packages"]), 9)
        svg = ET.parse(self.root / "assets/sourcefield.dark.svg")
        versions = [item.text for item in svg.findall(".//{*}text[@data-part='version']")]
        self.assertNotIn("Planned", versions)

        for relative in READMES:
            readme = (self.root / relative).read_text(encoding="utf-8")
            self.assertIn("[Doka.Scim](https://github.com/doka-labs/Doka.Scim)", readme)
            self.assertNotIn("(planned)", readme)
            self.assertIn("nuget.org/packages/Doka.Scim", readme)

    def test_hidden_project_cannot_supply_a_public_release_policy(self):
        """Reject an invalid policy before replacing a valid publication."""
        # Arrange
        self._generate()
        outputs = self._owned_outputs()
        path = self.root / "config/organization.toml"
        text = path.read_text(encoding="utf-8")
        header, mysql, following = text.split("[[projects]]", 2)
        # Without an explicit policy, a hidden project would simply have no release lines.
        hidden = mysql.replace("[projects.packages]", "show_in_readme = false\n\n[projects.packages]\n"
                               "release_lines = true", 1)
        path.write_text("[[projects]]".join((header, hidden, following)), encoding="utf-8")

        # Act
        result = self._command()

        # Assert
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("mysql requires a visible public project", result.stderr)
        self.assertEqual(self._owned_outputs(), outputs)

    def test_locked_replay_uses_captured_import_and_restores_missing_outputs(self):
        """Replay reproduces captured content even if the current local organization was edited."""
        # Arrange
        self._generate()
        outputs = self._owned_outputs()
        self._change_canonical_summary()
        (self.root / "assets/sourcefield.dark.svg").unlink()
        (self.root / "docs/profile-state.json").unlink()

        # Act
        self._generate("--locked")

        # Assert
        self.assertEqual(self._owned_outputs(), outputs)

    def test_missing_canonical_manifest_leaves_outputs_unchanged(self):
        """Ordinary generation cannot replace valid outputs after losing its shared authored input."""
        # Arrange
        self._generate()
        (self.root / "config/organization.toml").unlink()
        outputs = self._owned_outputs()

        # Act
        result = self._command()

        # Assert
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cannot read local organization manifest", result.stderr)
        self.assertEqual(self._owned_outputs(), outputs)

    def test_corrupt_captured_snapshot_fails_replay_without_mutating_outputs(self):
        """A valid JSON snapshot with changed bytes must fail the recorded replay digest."""
        # Arrange
        self._generate()
        snapshot = self.root / "assets/source-snapshot.json"
        snapshot.write_bytes(snapshot.read_bytes() + b"\n")
        outputs = self._owned_outputs()

        # Act
        result = self._command("--locked")

        # Assert
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("generation provenance input digest mismatch: source-snapshot.json", result.stderr)
        self.assertEqual(self._owned_outputs(), outputs)

    def test_changed_profile_rejects_locked_replay_without_mutating_outputs(self):
        """Locked replay requires the captured consumer profile even when its change is only a comment."""
        # Arrange
        self._generate()
        profile = self.root / "config/profile.toml"
        profile.write_bytes(profile.read_bytes() + b"\n# Consumer-authored drift.\n")
        outputs = self._owned_outputs()

        # Act
        result = self._command("--locked")

        # Assert
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(AUTHORED_DRIFT_DIAGNOSTIC, result.stderr)
        self.assertEqual(self._owned_outputs(), outputs)

    def test_corrupt_effective_render_snapshot_fails_replay_without_mutating_outputs(self):
        """The schema 2 record rejects changed effective rendering bytes independently of the durable source."""
        # Arrange
        self._generate()
        source_bytes = (self.root / "assets/source-snapshot.json").read_bytes()
        render_path = self.root / "assets/render-snapshot.json"
        render_path.write_bytes(render_path.read_bytes() + b"\n")
        outputs = self._owned_outputs()

        # Act
        result = self._command("--locked")

        # Assert
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("generation provenance input digest mismatch: render-snapshot.json", result.stderr)
        self.assertEqual((self.root / "assets/source-snapshot.json").read_bytes(), source_bytes)
        self.assertEqual(self._owned_outputs(), outputs)


if __name__ == "__main__":
    unittest.main()
