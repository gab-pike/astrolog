
# Astrolog MCP Server

An optional Model Context Protocol extension for Astrolog,
allowing AI assistants to retrieve live astrological data
and interpret saved natal charts.

## Features

- Live planetary positions and zodiac placements
- Moon phase and illumination
- Retrograde planets and astrological points
- Current planetary aspects with configurable orb filtering
- Dynamic discovery of saved natal charts
- Natal chart retrieval by name
- Personal planetary transits by name
- Multi-person comparative readings

## Architecture

The MCP server communicates with Astrolog through its
existing REST API.

It does not modify Astrolog's calculation engine,
frontend, saved charts, database, or configuration.

The MCP server runs as an independent Docker container
using Streamable HTTP transport.

## Available Tools

| Tool | Description |
|---|---|
| get_current_sky | Complete current astrology snapshot |
| get_planet_position | Current placement of a planet |
| get_moon_info | Lunar phase, illumination and placement |
| get_retrogrades | Retrograde planets and points |
| get_current_aspects | Current aspects filtered by orb |
| list_saved_charts | Discover saved natal charts |
| get_natal_chart | Retrieve a natal chart by name |
| get_personal_transits | Retrieve transits for a saved chart |

All tools are read-only.

## Installation

An existing, reachable Astrolog instance is required.

Copy the example configuration:

    cp .env.example .env

Edit .env and enter the address of your Astrolog instance.

Build and start the MCP service:

    docker compose -p astrolog-mcp -f docker-compose.mcp.yml up -d --build

The default local MCP endpoint is:

    http://127.0.0.1:8767/mcp

## Home Assistant Integration

Install the Model Context Protocol Client integration.

For remote clients, configure an appropriate network
binding and permitted Host header, and restrict access
to authorized clients before connecting.

Enter the MCP server URL, then enable the Astrolog
AI toolset for the desired conversation agent.

## Privacy and Security

The MCP server can access all saved charts in Astrolog.

Raw birth details are excluded from MCP tool responses.
Calculated chart data should still be treated as private.

DNS rebinding protection is enabled.

The server does not currently implement client
authentication. Host header validation is not a
substitute for authentication.

Do not expose this service publicly. Restrict access
to trusted clients using appropriate network controls.

## Development

The MCP extension is independent of Astrolog's original
Python dependencies and Docker configuration.

Stopping or removing the MCP service does not affect
the original Astrolog application.
