"""Protect approved organization content without requiring an installed generator."""

import json
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQL_SERVER_PACKAGE = "Doka.EntityFrameworkCore.SafeMigrations.SqlServer"
# In display order, because the slots of the layout follow the order of the projects.
PROJECT_CENTERS = {
    "mysql": [390, 375],
    "safe-migrations": [900, 300],
    "nested-set": [1410, 375],
    "graph": [1606, 607],
    "relational-lab": [1410, 846],
    "scim": [900, 904],
    "workflows": [390, 846],
    "tabular": [194, 607],
}

FAMILIES = ["mysql", "safe-migrations", "nested-set", "tabular", "graph", "scim"]


def read_toml(path):
    """Read an authored TOML document using the standard library."""
    return tomllib.loads(path.read_text(encoding="utf-8"))


def label(project):
    """Return the full name of a project as the page and the README show it."""
    return project.get("full_name", project.get("prefix", "") + project.get("name", project["id"]))


def families(organization):
    """Map every project with packages to the packages that it lists."""
    return {project["id"]: project["packages"] for project in organization["projects"] if "packages" in project}


class AuthoredOrganizationTests(unittest.TestCase):
    """Keep the approved consumer identity, canonical content, and layout explicit."""

    def test_profile_imports_canonical_content_and_maintainer_once(self):
        """The profile owns presentation while the local organization owns shared content."""
        # Arrange
        profile = read_toml(ROOT / "config/profile.toml")
        organization = read_toml(ROOT / "config/organization.toml")

        # Act
        owner = organization["organization"]

        # Assert
        self.assertEqual(profile["imports"], [{"path": "organization.toml"}])
        self.assertEqual(owner["id"], "doka-labs")
        self.assertFalse({"account", "nuget_owner"} & owner.keys())
        self.assertEqual(profile["profile"]["organization"], owner["id"])
        self.assertEqual(profile["profile"]["username"], owner["id"])
        self.assertEqual(profile["profile"]["variant"], "organization")
        self.assertEqual(owner["maintainer"], {
            "username": "kdominic89",
            "role": "Administrator & Core Maintainer",
            "url": "https://github.com/kdominic89",
        })
        self.assertFalse({"owner", "owners", "projects", "packages", "technologies", "order"} & profile.keys())
        self.assertNotIn("maintainer", profile["profile"])
        self.assertEqual(profile["collection"]["github_organizations"], [owner["id"]])
        self.assertEqual(profile["collection"]["nuget_owner"], owner["id"])
        self.assertFalse(profile["collection"].get("github_user"))
        self.assertFalse(profile["collection"]["collect_contributions"])
        self.assertFalse(profile["collection"].get("collect_private_repository_count"))

    def test_private_project_has_only_abstract_public_content(self):
        """RelationalLab remains an authored abstract project with no repository destination."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")

        # Act
        private_projects = [project for project in organization["projects"] if "repository" not in project]

        # Assert
        self.assertEqual([project["id"] for project in private_projects], ["relational-lab"])
        self.assertEqual(label(private_projects[0]), "RelationalLab")
        self.assertFalse({"packages", "visibility"} & private_projects[0].keys())

    def test_compact_layout_keeps_project_orbits_independent_of_package_rows(self):
        """Package positions must adapt to the number of active majors and providers."""
        # Arrange
        profile = read_toml(ROOT / "config/profile.toml")
        organization = read_toml(ROOT / "config/organization.toml")

        # Act
        [hub] = profile["layout"]["hubs"]

        # Assert
        self.assertEqual(organization["order"]["projects"], list(PROJECT_CENTERS))
        self.assertNotIn("publication_layout", profile["presentation"])
        self.assertEqual(set(profile["layout"]), {"hubs"})
        self.assertEqual((hub["id"], hub["at"], hub["size"], hub["project_size"]), ("doka-labs", [900, 599], 95, 68))
        self.assertEqual([slot["at"] for slot in hub["slots"]], list(PROJECT_CENTERS.values()))
        self.assertTrue(all("curve" in slot for slot in hub["slots"]))

    def test_release_policies_belong_only_to_the_six_public_package_projects(self):
        """Workflows has no NuGet family and private projects cannot supply public policies."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")
        projects = {project["id"]: project for project in organization["projects"]}

        # Act
        published = families(organization)

        # Assert
        self.assertEqual(organization["order"]["release_lines"], FAMILIES)
        self.assertEqual(set(published), set(FAMILIES))
        self.assertEqual(set(projects), set(PROJECT_CENTERS))
        self.assertEqual(projects["workflows"]["stack"], ["GitHub Actions", "YAML"])
        self.assertEqual(organization["organization"]["repository_caption"], "selected-projects")
        for identifier, family in published.items():
            project = projects[identifier]
            self.assertEqual(project["repository"], label(project))
            self.assertTrue(project.get("show_in_readme", True))
            self.assertTrue(family.get("release_lines", True))
            self.assertNotIn("nuget_owner", family)

    def test_sql_server_badge_maps_to_the_published_adapter(self):
        """Compact badges retain their destinations independently of their row positions."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")

        # Act
        package = next(item for item in families(organization)["safe-migrations"]["known"]
                       if item["id"] == SQL_SERVER_PACKAGE)

        # Assert
        self.assertEqual(package["badge"], "sql-server")
        for icon in ("badges/sql-server.svg", "provider-sql-server.svg"):
            self.assertTrue((ROOT / "config/icons" / icon).is_file(), icon)

    def test_published_scim_packages_are_not_marked_as_planned(self):
        """Released packages stay visible without a new registry observation."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")

        # Act
        packages = families(organization)["scim"]["known"]

        # Assert
        self.assertEqual(len(packages), 9)
        for package in packages:
            self.assertLessEqual(package.keys(), {"id", "name", "summary", "badge", "icon"})

    def test_every_project_connection_names_a_purpose_and_an_own_package(self):
        """Each project explains its technologies, and package connections stay in its own family."""
        # Arrange
        organization = read_toml(ROOT / "config/organization.toml")
        packages = {identifier: {item["id"] for item in family["known"]}
                    for identifier, family in families(organization).items()}

        # Act
        connections = [(project["id"], item) for project in organization["projects"]
                       for role in ("built", "integrates", "supports") for item in project.get(role, [])]

        # Assert
        self.assertEqual({identifier for identifier, _ in connections}, set(PROJECT_CENTERS))
        for identifier, item in connections:
            self.assertTrue(item["for"].strip(), identifier)
            self.assertTrue(item["with"], identifier)
            if "package" in item:
                self.assertIn(item["package"], packages[identifier])

    def test_imported_history_keeps_every_published_day_since_september(self):
        """The actual consumer retains the published days since its first state."""
        # Arrange
        directory = ROOT / "docs/history"

        # Act
        lines = (directory / "history.jsonl").read_text(encoding="utf-8").splitlines()
        records = [json.loads(line) for line in lines]
        days = [record["at"][:10] for record in records]

        # Assert
        self.assertEqual([path.name for path in directory.iterdir()], ["history.jsonl"])
        self.assertEqual(records[0]["version"], 1)
        self.assertEqual(days[0], "2026-09-06")
        self.assertEqual(days, sorted(days))
        self.assertGreaterEqual(len(set(days)), 116)


if __name__ == "__main__":
    unittest.main()
