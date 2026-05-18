# Ticket Auto Claimer

Discord ticket auto-claim utility with configurable delay, server whitelist, optional polling, and proxy support.

> Security note: never commit real Discord tokens, proxy credentials, or server-specific private data. This repository uses `DISCORD_TOKEN` from the environment and includes only placeholder values.
>
> Compliance note: review Discord's Terms of Service and the rules of any server where this tool is used. Self-automation can violate platform or community rules.

## Features

- Detects ticket channels and ticket threads by configurable channel-name keywords.
- Clicks matching claim buttons automatically.
- Supports manual claim commands.
- Supports optional polling for delayed channel access.
- Supports optional server whitelist.
- Supports optional proxy rotation and proxy health checks.
- Keeps duplicate-processing state to avoid repeated claims on the same message.

## Requirements

- Python 3.10+
- `discord.py-self`
- `aiohttp`

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set your token locally:

```bash
DISCORD_TOKEN=your_token_here
```

Do not commit `.env`.

## Usage

```bash
python src/ticket_auto_claimer.py
```

## Commands

```text
!toggleclaim                    Enable or disable auto-claim
!forceclaim                     Force a manual claim in the current channel
!setdelay <seconds>             Set the claim delay, from 0 to 30 seconds
!togglepolling                  Enable or disable periodic verification
!setpolling <seconds>           Set the polling interval, from 5 to 60 seconds

!listservers                    List all servers with IDs
!addserver <ID>                 Add a server to the whitelist
!removeserver <ID>              Remove a server from the whitelist
!clearservers                   Clear the whitelist

!toggleproxy                    Enable or disable proxies
!listproxies                    List configured proxies
!addproxy <url>                 Add a proxy URL
!removeproxy <index>            Remove proxy by index
!testproxy [index]              Test one proxy or all proxies
!togglerotation                 Enable or disable proxy rotation

!ping                           Show latency
!limpar [amount]                Delete your own recent messages
!debugticket                    Show current channel diagnostics
!help                           Show command help
```

## Recommended setup

```text
!setdelay 1
!togglepolling
!setpolling 10
```

## Repository safety checklist

- No hardcoded Discord token.
- No real proxy credentials.
- No private server IDs.
- Local `.env` ignored by Git.
- All public documentation is written in English.
