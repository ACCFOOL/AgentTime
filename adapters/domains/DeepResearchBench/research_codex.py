"""Require this task's MCP world before Codex builds its initial tool catalog."""
import shlex


def install():
    from harbor.agents.installed.codex import Codex

    def register(self):
        servers = self.mcp_servers
        if len(servers) != 1 or servers[0].name != 'world' or servers[0].url != 'http://world:8000/mcp':
            raise ValueError('Unexpected DeepResearch Bench MCP server configuration')
        config = ('[mcp_servers.world]\nurl = "http://world:8000/mcp"\n'
                  'required = true\nstartup_timeout_sec = 180\ntool_timeout_sec = 90\n')
        return f'printf %s {shlex.quote(config)} >> "$CODEX_HOME/config.toml"'

    Codex._build_register_mcp_servers_command = register
