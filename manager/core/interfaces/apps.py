#!/usr/bin/env python3
from abc import ABC, abstractmethod
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ServiceTag(str, Enum):
    MANAGER = "manager"
    FRONTEND = "frontend"
    BACKEND = "backend"
    DB = "db"
    WORKER = "worker"
    FASTAPI = "fastapi"


class Lifecycle(str, Enum):
    SLEEP = "sleep"
    ALWAYS_ON = "always_on"
    ON_DEMAND = "on_demand"


class AppConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[1] = 1
    name: str = Field(..., min_length=1, pattern=r"^[a-z0-9_-]+$")
    tags: list[ServiceTag] = Field(default_factory=list)
    life_cycle: Lifecycle = Lifecycle.SLEEP
    dev: list[Literal["hot_reload", "debug_logs", "expose_ports"]] = Field(default_factory=list)
    active: bool = True
    dependencies: list[str] = Field(default_factory=list)
    env: list[str] = Field(default_factory=list)

    # Guards against YAML parsing empty keys (e.g. "dev:") as None instead of []
    @field_validator("tags", "dev", "dependencies", "env", mode="before")
    @classmethod
    def coerce_none_to_list(cls, value):
        return [] if value is None else value


class AppsInterface(ABC):
    @abstractmethod
    def list_apps(self) -> list[str]:
        """Give back a list of apps with a service.yml file."""
        pass

    @abstractmethod
    def app_info(self, app_name: str) -> AppConfig:
        """Gives more detail for one app from its service.yml."""
        pass
