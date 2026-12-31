#!/usr/bin/env python3
from manager.core.interfaces.project import ProjectDomainInterface, ProjectStatusSchema, ProjectListSchema

class ProjectDomain(ProjectDomainInterface):
    def __init__(self,service_apps):
        self.service_apps = service_apps
        pass

    def get_status(self, payload: ProjectStatusSchema) -> dict:
        data = self.service_apps.app_info(payload.target)
        return {"project":payload.target,"data":data}

    def list_projects(self, payload: ProjectListSchema) -> dict:
        projects = self.service_apps.list_apps()
        return {"projects": projects}
