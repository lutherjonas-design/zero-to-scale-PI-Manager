#!/usr/bin/env python3
"""AI generated and tested by me"""

from pathlib import Path
from typing import Any, Callable

import yaml

from manager.core.interfaces.apps import AppConfig, AppsInterface


class ServiceSchemaMigrator:
    @staticmethod
    def v0_to_v1(data: dict[str, Any]) -> dict[str, Any]:
        upgraded = data.copy()
        if "Dependencies" in upgraded:
            upgraded.setdefault("dependencies", upgraded.pop("Dependencies"))
        if "lifecycle" in upgraded:
            upgraded.setdefault("life_cycle", upgraded.pop("lifecycle"))
        upgraded["schema_version"] = 1
        return upgraded

    @classmethod
    def upgrade(cls, data: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        migrations: list[Callable[[dict[str, Any]], dict[str, Any]]] = [
            cls.v0_to_v1,
        ]
        upgraded = data.copy()
        version = upgraded.get("schema_version", 0)

        if not isinstance(version, int) or isinstance(version, bool) or version < 0:
            raise ValueError(f"Invalid schema_version: {version!r}")
        if version > len(migrations):
            raise ValueError(f"Unsupported schema_version: {version}")

        was_migrated = version < len(migrations)
        while version < len(migrations):
            upgraded = migrations[version](upgraded)
            version = upgraded["schema_version"]

        return upgraded, was_migrated


class ProjectApps(AppsInterface):
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).resolve()

    def list_apps(self) -> list[str]:
        if not self.path.is_dir():
            raise NotADirectoryError(f"Project root is not a directory: {self.path}")
        return sorted(
            project_directory.name
            for project_directory in self.path.iterdir()
            if project_directory.is_dir() and (project_directory / "service.yml").is_file()
        )

    def app_info(self, app_name: str) -> AppConfig:
        project_directory = (self.path / app_name).resolve()
        if project_directory.parent != self.path:
            raise ValueError(
                f"Project directory must be an immediate subdirectory of {self.path}: "
                f"{project_directory}"
            )

        manifest_path = project_directory / "service.yml"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"No service.yml manifest found in {project_directory}")

        with manifest_path.open(encoding="utf-8") as manifest_file:
            data = yaml.safe_load(manifest_file)
        if not isinstance(data, dict):
            raise ValueError(f"Expected a YAML mapping in {manifest_path}")

        data.setdefault("name", app_name)
        data, was_migrated = ServiceSchemaMigrator.upgrade(data)
        config = AppConfig.model_validate(data)

        if was_migrated:
            manifest_path.write_text(
                yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False),
                encoding="utf-8",
            )

        return config
