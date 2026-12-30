#!/usr/bin/env python3
class CommandRegistry:
    def __init__(self) -> None:
        self.registry = {}

    def list_commands(self):
        return [
        f"({domain}, {command}) -> {func.__name__}"
        for (domain, command), (func, _) in self.registry.items()
    ]

    def add(self,key_domain:str,key_command:str,function, schema=None):
        if not (key_domain and key_command and function):
            raise KeyError("Domain, Command and function need to be given")
        self.registry[str(key_domain),str(key_command)] = (function,schema)

    def execute(self,key_domain:str,key_command:str,payload: dict | None):
        if (str(key_domain),str(key_command)) not in self.registry:
            raise KeyError(f"Domain:'{key_domain}', Command:'{key_command}' not registered")
        
        command,schema = self.registry[str(key_domain),str(key_command)]

        if not schema:
            if payload:
                raise ValueError(f"invalid input for domain:'{key_domain}', command:'{key_command}'")
            return command()

        payload = payload or {}
        validated_data = schema(**payload)
        return command(validated_data)
