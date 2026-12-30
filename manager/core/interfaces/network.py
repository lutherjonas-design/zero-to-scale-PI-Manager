#!/usr/bin/env python3
from abc import ABC, abstractmethod
from pydantic import BaseModel # pyright: ignore[reportMissingImports]

from manager.core.discovery.decorator import discovery_selector_namespace, discovery_method_tags

# ---------- Domain ----------

class NetworkBaseSchema(BaseModel):
    #model_config = ConfigDict(extra="forbid")
    pass

@discovery_selector_namespace("network")
class NetworkDomainInterface(ABC):
    @discovery_method_tags("status",["system","public"])
    @abstractmethod
    def status(self) -> dict:
        """Give back the state of the Software (traefik, Router, Tailscale)."""
        pass