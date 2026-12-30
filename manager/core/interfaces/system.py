from abc import ABC, abstractmethod
from pydantic import BaseModel # pyright: ignore[reportMissingImports]

from manager.core.discovery.decorator import discovery_selector_namespace, discovery_method_tags



class SystemBaseSchema(BaseModel):
    #model_config = ConfigDict(extra="forbid")
    pass

class SystemStatusSchema(SystemBaseSchema):
    target: str

@discovery_selector_namespace("system")
class SystemDomainInterface(ABC):
    @discovery_method_tags("temp",["system","public"])
    @abstractmethod
    def get_temps(self) -> dict:
        """give a list of all projects"""
        pass
    @discovery_method_tags("usage",["system"])
    @abstractmethod
    def get_usage(self) -> dict:
        "give mem, CPU and Network usage at this moment"
        pass