# Twinkly Wall architecture

Twinkly Wall owns playlists, card registration on the client, rendering, and
output. [Twinkly MCP](https://github.com/peterbb148/twinkly-mcp) owns the server,
HTTP and MCP APIs, command queue, and phone remote. Propose polling and card
catalog changes here. Propose API, queue, and remote changes in Twinkly MCP.
See its [integration guide](https://github.com/peterbb148/twinkly-mcp/blob/master/docs/INTEGRATION.md)
and [local server walkthrough](https://github.com/peterbb148/twinkly-mcp/blob/master/CONTRIBUTING.md).

## Preview and scheduled playback

1. [command.py](../src/twinkly_wall/command.py) dispatches `twinkly-cli say` to
   the Typer CLI in [cli.py](../src/twinkly_wall/cli.py). For a direct preview,
   the CLI builds the selected card from its options. For a numbered playlist
   preview, [config.py](../src/twinkly_wall/config.py) loads the YAML and the CLI
   selects the entry. Preview sends frames to
   [TerminalOutput](../src/twinkly_wall/outputs/terminal.py) or the
   [GIF writer](../src/twinkly_wall/outputs/gif.py).
2. `twinkly-cli wall` starts the [daemon](../src/twinkly_wall/daemon.py). It loads
   settings and the playlist, selects the output, and creates the
   [scheduler](../src/twinkly_wall/scheduler.py). The scheduler loops through the
   entries during operating hours, builds cards with the configured settings,
   applies transitions, and sends frames to the terminal or
   [Twinkly device](../src/twinkly_wall/outputs/twinkly.py).
3. In MCP mode the daemon also creates the [Wall polling client](../src/twinkly_wall/mcp_client.py).
   The client registers its card catalog, polls for commands over HTTP, and
   converts commands to cards. The scheduler plays those cards between or in
   place of playlist frames. `--mcp-only` skips the local playlist.

## Cards and frames

The [card base and registry](../src/twinkly_wall/cards/base.py) define
`Card.frames(context)`. `CardContext` provides configuration, orientation, and
available data sources. Each card chooses its canvas dimensions using the
constants in [types.py](../src/twinkly_wall/types.py) and yields an RGB frame
and a hold time in seconds. Duration and repeat behavior come from the card
and its configuration. The preview or scheduler consumes the iterator and
holds each displayed frame for the requested time.

A new Python card implements `Card`, registers a unique type with
`@register_card`, and is imported by [cards/__init__.py](../src/twinkly_wall/cards/__init__.py).
An external YAML definition names and configures an existing card type.
It is loaded by the same registry and does not add a Python renderer. See
[external definitions in the CLI guide](CLI.md) for directory and precedence rules.

The [canvas](../src/twinkly_wall/canvas.py) draws RGB pixels. Logical landscape
frames are 50 columns by 10 rows and portrait frames are 10 by 50. Card layout
describes the intended frame shape. The wire-edge orientation in
[types.py](../src/twinkly_wall/types.py) describes how the mounted display should
receive and present that frame. Test the intended layout and the output mapping
separately. Start with the [card tests](../tests/test_cards_base.py),
[portrait card tests](../tests/test_cards_portrait.py),
[external definition tests](../tests/test_external_cards.py),
[scheduler tests](../tests/test_scheduler.py), and
[display mapping tests](../tests/test_display_mapping.py).

## Run preview and scheduled playback locally

From a clean Wall checkout using the [contributor setup](../CONTRIBUTING.md),
create temporary settings and a playlist. Keep the temporary directory for the
MCP check below.

```bash
demo_dir=$(mktemp -d)
cat > "$demo_dir/settings.yaml" <<'YAML'
operating_hours:
  enabled: false
YAML
cat > "$demo_dir/cards.yaml" <<'YAML'
cards:
  - type: clock
    duration: 1
  - type: text
    text: Local playlist
    duration: 1
YAML

uv run --locked twinkly-cli say preview --playlist "$demo_dir/cards.yaml" \
  --id 1 --gif "$demo_dir/clock.gif"
uv run --locked twinkly-cli wall --terminal \
  --settings "$demo_dir/settings.yaml" --cards "$demo_dir/cards.yaml"
```

Open `clock.gif` to see the selected clock card. The daemon should log
`Playing card: clock` and `Playing card: text` and display both cards in sequence.
Stop it with Ctrl+C.

## Run Wall against a local Twinkly MCP server

From a clean Twinkly MCP checkout, use the [server's setup guide](https://github.com/peterbb148/twinkly-mcp/blob/master/CONTRIBUTING.md)
and start Uvicorn in a separate terminal. This uses a throwaway key and binds
only to loopback.

```bash
uv sync --locked --python 3.11.17
TWINKLY_API_KEY=local-smoke-test uv run --locked uvicorn twinkly_mcp.server:app \
  --host 127.0.0.1 --port 18765
```

In the Wall checkout, using the temporary settings above, start the actual
daemon with terminal output.

```bash
TWINKLY_API_KEY=local-smoke-test uv run --locked twinkly-cli wall --terminal \
  --mcp-only --mcp-server http://127.0.0.1:18765 --settings "$demo_dir/settings.yaml"
```

Wait until Wall logs `Starting MCP-only loop`. This indicates that initial queue
synchronization has finished. In a third terminal, queue a message on the local server.

```bash
curl --fail --silent --show-error http://127.0.0.1:18765/health
curl --fail --silent --show-error http://127.0.0.1:18765/api/twinklysay \
  -H 'Authorization: Bearer local-smoke-test' \
  -H 'Content-Type: application/json' \
  --data '{"text":"Hello from a local checkout"}'
```

Expect a healthy status and a queued command ID. The server logs card
registration and polling requests. Wall logs `Playing MCP card: twinklysay` and
scrolls the message in the terminal. Stop both processes with Ctrl+C.

This exercises the actual HTTP server, Wall registration, incremental polling,
card scheduling, and terminal rendering. It uses no hardware, production
credentials, or hosted playback service.
