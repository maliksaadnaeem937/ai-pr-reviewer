from dataclasses import dataclass


@dataclass
class MCPConfig:

    server_name: str = "github"

    transport: str = "stdio"