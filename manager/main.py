#!/usr/bin/env python3
from contextlib import asynccontextmanager
from fastapi import FastAPI #pyright: ignore[reportMissingImports]
import logging

from manager.core import interfaces
from manager.core.config import REPO_APPS
from manager.core.discovery.engine import DiscoverEngine
from manager.core.registry.command_registry import CommandRegistry
from manager.core.socket.socket_server import UnixSocketServer

from manager.domain.project import ProjectDomain
from manager.services.apps import ServiceApps




logging.basicConfig(level=logging.INFO)
logger_lifespan = logging.getLogger("lifespan")

@asynccontextmanager
async def lifespan(app: FastAPI):
    service_apps = ServiceApps(REPO_APPS)
    project_handler = ProjectDomain(service_apps=service_apps)

    public_command_registry,system_command_registry = CommandRegistry(), CommandRegistry()
    auto_discovery = DiscoverEngine({"public":public_command_registry,"system":system_command_registry})
    auto_discovery.fill_command_registry(interfaces, [project_handler])
    logger_lifespan.info(system_command_registry.list_commands())

    socket_handler = UnixSocketServer(command_handler = system_command_registry)
    
    # If possible this should be last, since it will work without needing the yield point.
    socket_handler.start()
    logger_lifespan.info("Startet Socket-Listener")

    yield

    logger_lifespan.info("Shutdown startet...")
    socket_handler.stop()
    logger_lifespan.info("Shutdown done")

app = FastAPI(lifespan=lifespan)
