"""Protect approved organization content without requiring an installed generator."""

import json
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQL_SERVER_PACKAGE = "Doka.EntityFrameworkCore.SafeMigrations.SqlServer"
PROJECT_CENTERS = {
    "mysql": [390, 375],
    "safe-migrations": [900, 300],
    "nested-set": [1410, 375],
    "tabular": [194, 607],
    "graph": [1606, 607],
    "workflows": [390, 846],
    "scim": [900, 904],
    "relational-lab": [1410, 846],
}

FAMILIES = ["mysql", "safe-migrations", "nested-set", "tabular", "graph", "scim"]


def read_toml(path):
    """Read an authored TOML document using the standard library."""
    return tomllib.loads(path.read_text(encoding="utf-8"))


class AuthoredOrganizationTests(unittest.TestCase):
    """Keep the approved consumer identity, canonical content, and layout explicit."""

    def test_profile_imports_canonical_content_and_maintainer_once(self):
        """The profile owns presentation while the local organization owns shared content."""
        # Arrange
        profile = read_toml(ROOT / "config/profile.toml")
        organization = read_toml(ROOT / "config/organization.toml")

        # Act
        imports = profile["imports"]

        # Assert
        self.assertEqual(imports, [{"id": organization["id"], "source": {
            "kind": "local", "path": "organization.toml",
        }}])
        self.assertEqual(organization["id"], "doka-labs")
        self.assertEqual(organization["owner"], "doka-labs")
        self.assertEqual(profile["profile"]["organization"], organization["owner"])
        self.assertEqual(profile["profile"]["username"], organization["owner"])
        self.assertEqual(profile["profile"]["variant"], "organization")
        self.assertEqual(organization["maintainer"], {
            "username": "kdominic89",
            "role": "Administrator & Core Maintainer",
            "url": "https://github.com/kdominic89",
        })
        self.assertFalse({"domains", "projects", "publications", "technologies", "maintainer"} & profile.keys())
        self.assertFalse(any(key.startswith("maintainer") for key in profile["profile"]))
        self.assertEqual(profile["collection"]["github_organizations"], [organization["owner"]])
        self.assertEqual(profile["collection"]["nuget_owner"], organization["owner"])
        self.assertFalse(profile["collection"].get("github_user"))
        self.assertFalse(profile["collection"]["collect_contributions"])
        self.assertFalse(profile["collection"]["collect_private_repository_count"])

    def test_private_project_has_only_abstract_public_content(self):
        """RelationalLab remains an authored abstract project with no repository destination."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")

        # Act
        private_projects = [project for project in organization["projects"]
                            if project["visibility"] == "private-abstract"]

        # Assert
        self.assertEqual([project["id"] for project in private_projects], ["relational-lab"])
        self.assertEqual(private_projects[0]["label"], "RelationalLab")
        self.assertFalse({"url", "repository"} & private_projects[0].keys())

    def test_compact_layout_keeps_project_orbits_independent_of_package_rows(self):
        """Package positions must adapt to the number of active majors and providers."""
        # Arrange
        profile = read_toml(ROOT / "config/profile.toml")
        anchors = {f"project:doka-labs/{name}": point for name, point in PROJECT_CENTERS.items()}

        # Act
        layout = profile["layout"]

        # Assert
        self.assertEqual(profile["presentation"]["publication_layout"], "compact")
        self.assertEqual(set(profile["presentation"]["curves"]), set(anchors))
        self.assertEqual(layout["overrides"], {"domain:doka-labs": [900, 599], **anchors})
        self.assertEqual(layout["radii"], {"domain:doka-labs": 95, **dict.fromkeys(anchors, 68)})

    def test_release_policies_belong_only_to_the_six_public_package_projects(self):
        """Workflows has no NuGet family and private projects cannot supply public policies."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")
        projects = {project["id"]: project for project in organization["projects"]}

        # Act
        publications = organization["publications"]

        # Assert
        self.assertEqual([item["id"] for item in publications], FAMILIES)
        self.assertEqual(set(projects), set(PROJECT_CENTERS))
        self.assertEqual(projects["workflows"]["display_stack"], ["GitHub Actions", "YAML"])
        self.assertEqual(organization["repository_caption"]["source"], "selected-projects")
        for family in publications:
            project = projects[family["id"]]
            self.assertEqual(project["visibility"], "public")
            self.assertEqual(project["repository"], f"doka-labs/{family['label']}")
            self.assertEqual(family["owner"], organization["owner"])
            self.assertTrue(family["family_info"]["release_policy"])

    def test_sql_server_badge_maps_to_the_published_adapter(self):
        """Compact badges retain their destinations independently of their row positions."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")
        family = next(item for item in organization["publications"] if item["id"] == "safe-migrations")
        info = family["family_info"]

        # Act
        badge = next(item for item in info["badges"] if item["label"] == "SQL Server")

        # Assert
        self.assertEqual(badge["package"], SQL_SERVER_PACKAGE)
        self.assertEqual(badge["icon"], "provider-sqlserver")
        self.assertIn(badge["icon"], organization["icons"])
        package = next(item for item in family["packages"] if item["id"] == SQL_SERVER_PACKAGE)
        self.assertEqual(package["url"], f"https://www.nuget.org/packages/{SQL_SERVER_PACKAGE}/")

    def test_scim_plans_carry_no_assumed_release_or_destination(self):
        """Only verified registry observations can promote an authored plan."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")
        scim = next(item for item in organization["publications"] if item["id"] == "scim")

        # Act
        plans = scim["family_info"]["planned"]

        # Assert
        self.assertEqual(scim["packages"], [])
        self.assertEqual(len(plans), 9)
        self.assertEqual({plan["id"] for plan in plans}, set(scim["family_info"]["package_icons"]))
        for plan in plans:
            self.assertEqual(set(plan), {"id", "label", "summary"})

    def test_every_project_connection_names_a_declared_technology_and_package(self):
        """Each project explains its technologies, and package connections stay in its own family."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")
        technologies = {item["id"] for item in organization["technologies"]}
        packages = {
            family["id"]: {item["id"] for item in (*family["packages"], *family["family_info"].get("planned", []))}
            for family in organization["publications"]
        }

        # Act
        connections = [(project["id"], item) for project in organization["projects"]
                       for item in project.get("connections", [])]

        # Assert
        self.assertEqual({identifier for identifier, _ in connections}, set(PROJECT_CENTERS))
        self.assertEqual({item["technology"] for _, item in connections}, technologies)
        for identifier, item in connections:
            self.assertIn(item["role"], {"implemented-with", "integrates", "targets"}, identifier)
            self.assertTrue(item["purpose"].strip(), identifier)
            if "package" in item:
                self.assertIn(item["package"], packages[identifier])

    def test_imported_history_keeps_every_published_day_since_september(self):
        """The actual consumer retains the published days since its first state."""
        # Arrange
        directory = ROOT / "docs/history"

        # Act
        index = json.loads((directory / "index.json").read_text(encoding="utf-8"))
        timeline = json.loads((directory / index["timeline"]).read_text(encoding="utf-8"))
        archives = {path.name for path in directory.glob("*.json")} - {"index.json", index["timeline"]}

        # Assert
        self.assertEqual(index["schema_version"], 3)
        self.assertEqual(timeline["dates"][0], "2026-09-06")
        self.assertGreaterEqual(len(timeline["dates"]), 116)
        self.assertEqual({item["file"] for item in index["states"]}, archives)


if __name__ == "__main__":
    unittest.main()
