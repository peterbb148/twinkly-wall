# Build your first card

Start from a clean fork following the [contributor guide](../CONTRIBUTING.md).
You will build a three-frame animation that moves a cyan dot across the middle
of a landscape display and down the middle of a portrait display. The card
needs no device, server, credentials, or external assets.

## Create and register the card

Create `src/twinkly_wall/cards/tutorial_dot.py`.

```python
"""A small moving-dot animation for the first-card tutorial."""

from collections.abc import Iterator

from ..canvas import Canvas
from ..types import CYAN, HEIGHT, PORTRAIT_HEIGHT, PORTRAIT_WIDTH, WIDTH, Frame, mount_rotation
from .base import Card, CardContext, CardLayout, register_card


@register_card
class TutorialDotCard(Card):
    """Move a cyan dot three positions along the long axis."""

    card_type = "tutorial_dot"
    layout = CardLayout.adaptive

    def frames(self, ctx: CardContext) -> Iterator[tuple[Frame, float]]:
        """Yield one frame per position, holding each for 0.2 seconds."""
        portrait = mount_rotation(ctx.orientation) % 180 != 0
        width, height = (PORTRAIT_WIDTH, PORTRAIT_HEIGHT) if portrait else (WIDTH, HEIGHT)
        for offset in (-1, 0, 1):
            canvas = Canvas(width, height)
            x = width // 2 + (0 if portrait else offset)
            y = height // 2 + (offset if portrait else 0)
            canvas.set_pixel(x, y, CYAN)
            yield canvas.copy(), 0.2
```

Add the import below to [cards/__init__.py](../src/twinkly_wall/cards/__init__.py)
in alphabetical module order and add `"TutorialDotCard"` to its `__all__` list.
Loading the module runs the decorator, which registers the `tutorial_dot` type.

```python
from .tutorial_dot import TutorialDotCard
```

## Configure and preview

Create `tutorial-cards.yaml` in the repository root. The playlist supplies a
one-second upper bound for GIF capture. The card itself emits three frames.

```yaml
cards:
  - type: tutorial_dot
    duration: 1
```

Select entry 1 and preview it for each mount. With wires on the right, the dot
should move horizontally. With wires on top, it should move vertically.

```bash
uv run --locked twinkly-cli say preview --playlist tutorial-cards.yaml --id 1 --orientation right
uv run --locked twinkly-cli say preview --playlist tutorial-cards.yaml --id 1 --orientation top
```

Record bounded GIFs of both orientations.

```bash
uv run --locked twinkly-cli say preview --playlist tutorial-cards.yaml --id 1 \
  --orientation right --record-duration 1 --gif /tmp/tutorial-dot-landscape.gif
uv run --locked twinkly-cli say preview --playlist tutorial-cards.yaml --id 1 \
  --orientation top --record-duration 1 --gif /tmp/tutorial-dot-portrait.gif
```

Open the GIFs and confirm there are three distinct positions in each. See the
[CLI guide](CLI.md) for recording and mount options.

## Test the card

Create `tests/test_tutorial_dot.py`. The test uses the registry to create the
card and checks dimensions, timing, and lit pixels in both layouts.

```python
import pytest

from twinkly_wall.cards import CardContext, create_card
from twinkly_wall.types import BLACK, CYAN, Orientation


@pytest.mark.parametrize(
    ("orientation", "width", "height", "positions"),
    [
        (Orientation.right, 50, 10, [(24, 5), (25, 5), (26, 5)]),
        (Orientation.top, 10, 50, [(5, 24), (5, 25), (5, 26)]),
    ],
)
def test_tutorial_dot(
    orientation: Orientation, width: int, height: int, positions: list[tuple[int, int]]
) -> None:
    """Check that the registered card moves one pixel along the long axis."""
    card = create_card("tutorial_dot")
    assert card is not None
    frames = list(card.frames(CardContext(orientation=orientation)))
    assert len(frames) == len(positions)
    for (frame, delay), position in zip(frames, positions, strict=True):
        assert len(frame) == height
        assert all(len(row) == width for row in frame)
        assert delay == pytest.approx(0.2)
        lit = {
            (x, y): color
            for y, row in enumerate(frame)
            for x, color in enumerate(row)
            if color != BLACK
        }
        assert lit == {position: CYAN}
```

Run `uv run --locked pytest tests/test_tutorial_dot.py`. Expect two passing
cases. The CLI test `test_card_layout_filter_preserves_playlist_ids` in
[tests/test_cli.py](../tests/test_cli.py) asserts the complete adaptive catalog.
Update its final assertion to include your new card in alphabetical order.

```python
    assert adaptive.output.splitlines() == [
        "Registered cards:",
        " - orientation_test [adaptive]",
        " - tutorial_dot [adaptive]",
    ]
```

Then run the full checks in the [contributor guide](../CONTRIBUTING.md).

## Share the result

In your draft PR, link the issue, describe the card and test results, and drag
both GIFs into the PR description under **Visual evidence**. Label each GIF
with its orientation and say that you verified the terminal and GIF outputs.
Keep generated previews out of the source diff unless they serve as project
documentation.

Cards added to the Wall registry are announced to the server through the
existing catalog registration. A visual card alone can be added here.
A change to the command payload, server validation, or remote controls may also
require a companion Twinkly MCP change. Use the
[architecture guide](ARCHITECTURE.md) for a local integration check.

## Verify the published example

The standard CI test suite reproduces these snippets in a temporary directory.
To run that same check locally, use
`uv run --locked pytest tests/test_first_card_tutorial.py`.
