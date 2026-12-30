#!/usr/bin/env python3
from pathlib import Path

import pytest
import yaml

from manager.core.interfaces.apps import Lifecycle
from manager.services.apps import ProjectApps, ServiceSchemaMigrator


def create_app(root: Path, folder_name: str, yaml_content: str) -> Path:
    """Helper to create an app folder with a service.yml file."""
    app_dir = root / folder_name
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "service.yml").write_text(yaml_content, encoding="utf-8")
    return app_dir


class TestListApps:
    def test_finds_valid_apps_only(self, tmp_path: Path) -> None:
        create_app(tmp_path, "web", "name: web\n")
        (tmp_path / "empty-folder").mkdir()
        create_app(tmp_path / "nested", "sub-app", "name: sub-app\n")

        assert ProjectApps(tmp_path).list_apps() == ["web"]


class TestAppInfo:
    def test_reads_valid_config(self, tmp_path: Path) -> None:
        create_app(tmp_path, "my-app", "schema_version: 1\nlife_cycle: sleep\n")

        app = ProjectApps(tmp_path).app_info("my-app")

        assert app.name == "my-app"
        assert app.life_cycle == Lifecycle.SLEEP

    def test_blocks_path_traversal(self, tmp_path: Path) -> None:
        create_app(tmp_path / "nested", "sub-app", "name: sub-app\n")

        with pytest.raises(ValueError, match="immediate subdirectory"):
            ProjectApps(tmp_path).app_info("nested/sub-app")

        with pytest.raises(ValueError, match="immediate subdirectory"):
            ProjectApps(tmp_path).app_info("../outside")


class TestSchemaMigration:
    def test_v0_to_v1_in_memory(self) -> None:
        old_data = {"name": "api", "Dependencies": ["db"], "lifecycle": "always_on"}

        upgraded, was_migrated = ServiceSchemaMigrator.upgrade(old_data)

        assert was_migrated is True
        assert upgraded["schema_version"] == 1
        assert upgraded["dependencies"] == ["db"]
        assert upgraded["life_cycle"] == "always_on"

    def test_migrates_and_saves_file_on_disk(self, tmp_path: Path) -> None:
        app_dir = create_app(
            tmp_path,
            "api",
            "name: api\nDependencies: [db]\nlifecycle: always_on\n",
        )

        ProjectApps(tmp_path).app_info("api")

        saved_yaml = yaml.safe_load((app_dir / "service.yml").read_text(encoding="utf-8"))
        assert saved_yaml["schema_version"] == 1
        assert "Dependencies" not in saved_yaml

    def test_rejects_future_schema_version(self, tmp_path: Path) -> None:
        create_app(tmp_path, "api", "schema_version: 99\nname: api\n")

        with pytest.raises(ValueError, match="Unsupported schema_version"):
            ProjectApps(tmp_path).app_info("api")
