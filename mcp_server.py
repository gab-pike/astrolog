import os
from mcp.server.transport_security import TransportSecuritySettings
from mcp.server.fastmcp import FastMCP

from mcp_tools import (
    get_current_sky,
    get_planet_position,
    get_moon_info,
    get_retrogrades,
    get_current_aspects,
    list_saved_charts,
    get_natal_chart,
    get_personal_transits,
)


mcp = FastMCP(
    "Astrolog",
    instructions=(
        "Provides live astronomical and astrological "
        "information from the self-hosted Astrolog API. "
        "All calculations are performed by Astrolog "
        "using Swiss Ephemeris. "
        "All tools are read-only. "
        "Never invent planetary positions or aspects. "
        "Use list_saved_charts to discover available "
        "natal charts. "
        "Retrieve natal charts and personal transits "
        "by their saved names. "
        "Multiple charts may be retrieved in a single "
        "conversation for comparative interpretation. "
        "Keep each person's astrological data distinct. "
        "Ask for clarification if the intended chart "
        "cannot be identified unambiguously."
    ),
    host="0.0.0.0",
    port=8767,
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[
            host.strip()
            for host in os.environ.get(
                "MCP_ALLOWED_HOSTS",
                "127.0.0.1:*,localhost:*"
            ).split(",")
            if host.strip()
        ],
        allowed_origins=[]
    )
)


# Collective astrology tools
mcp.tool()(get_current_sky)
mcp.tool()(get_planet_position)
mcp.tool()(get_moon_info)
mcp.tool()(get_retrogrades)
mcp.tool()(get_current_aspects)


# Saved chart library tools
mcp.tool()(list_saved_charts)
mcp.tool()(get_natal_chart)
mcp.tool()(get_personal_transits)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
