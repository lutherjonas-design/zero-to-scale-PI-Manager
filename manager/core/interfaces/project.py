#!/usr/bin/env python3
from abc import ABC, abstractmethod
from pydantic import BaseModel # pyright: ignore[reportMissingImports]

from manager.core.discovery.decorator import discovery_selector_namespace, discovery_method_tags

# ---------- Domain ----------

class ProjectBaseSchema(BaseModel):
    #model_config = ConfigDict(extra="forbid")
    pass

class ProjectStatusSchema(ProjectBaseSchema):
    target: str

class ProjectListSchema(ProjectBaseSchema):
    filter: str | None = None

@discovery_selector_namespace("Project")
class ProjectDomainInterface(ABC):
    @discovery_method_tags("status",["system","public"])
    @abstractmethod
    def get_status(self, payload:ProjectStatusSchema) -> dict:
        """Give back the state of a project."""
        pass
    @discovery_method_tags("list",["system","public"])
    @abstractmethod
    def list_projects(self, payload:ProjectListSchema) -> dict:
        """give a list of all projects"""
        pass