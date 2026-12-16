# Animation gallery

These Twinkly Wall cards were recorded locally at `1580505`. The two
landscape previews use a right wire edge. The portrait preview uses a top
wire edge. The captures use the [example settings](../../config/settings.example.yaml)
with both mirror flags disabled.

## Rainbow

![Bands of vivid color ripple across the wide display](rainbow.gif)

Source card [rainbow](../../src/twinkly_wall/cards/rainbow.py).

## Starfield

![White points and streaks travel outward across a dark landscape display](starfield.gif)

Source card [starfield](../../src/twinkly_wall/cards/starfield.py).

## Vertical torch

![A yellow-orange flame flickers from the bottom as embers rise up the tall display](torch-vertical.gif)

Source card [torch_vertical](../../src/twinkly_wall/cards/torch_vertical.py).

## Record these examples

From the repository root, use the [contributor setup](../../CONTRIBUTING.md)
and run the commands below. Each capture lasts at most two seconds, with a
fourfold pixel scale. Particle positions and frame timing can vary slightly
between recordings. This uses terminal preview and does not connect to a wall.

```bash
uv run --locked twinkly-cli say preview rainbow \
  --settings config/settings.example.yaml --duration 2 --orientation right \
  --scale 4 --gif docs/gallery/rainbow.gif
uv run --locked twinkly-cli say preview starfield \
  --settings config/settings.example.yaml --duration 2 --orientation right \
  --scale 4 --gif docs/gallery/starfield.gif
uv run --locked twinkly-cli say preview torch_vertical \
  --settings config/settings.example.yaml --duration 2 --orientation top \
  --scale 4 --gif docs/gallery/torch-vertical.gif
```

See the [first-card tutorial](../FIRST_CARD.md) to create and record your own
animation. The [publication review](../publication-review.md) records the
source and asset checks for these examples.
