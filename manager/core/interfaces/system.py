from abc import ABC, abstractmethod
from pydantic import BaseModel # pyright: ignore[reportMissingImports]

from manager.core.discovery.decorator import discovery_selector_namespace, discovery_method_tags



class SystemBaseSchema(BaseModel):
    #model_config = ConfigDict(extra="forbid")
    pass

class SystemStatusSchema(SystemBaseSchema):
    target: str

@discovery_selector_namespace("System")
class SystemDomainInterface(ABC):
    @discovery_method_tags("temp",["system","public"])
    @abstractmethod
    def get_temps(self) -> dict:
        """give a list of all projects"""
        pass