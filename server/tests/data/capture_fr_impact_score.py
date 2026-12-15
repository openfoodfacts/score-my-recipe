#!/usr/bin/env python
"""Capture (or re-capture) the OpenFoodFacts environmental impact response.

This records the raw response of the OFF v3 ``POST /api/v3/product_services``
call used by the french environmental impact score, so the integration-test
backend (``server/tests/integration_server.py``) can stub
``api.off.get_environmental_impact`` without hitting the network.

Run this script (network required, and valid credentials, see below) after
editing ``RECIPE`` below, or when the OFF ecobalyse computation changes. The
request is built by the production code (``api.off.get_environmental_impact``)
from an inline recipe, so the fixture stays consistent with the real pipeline.

Credentials: the ``product_services`` endpoint rejects anonymous calls. Set
``SCORE_MY_RECIPE_OFF_USER`` / ``SCORE_MY_RECIPE_OFF_PASSWORD`` in the
environment (or in ``server/.env``) first.

Usage (from the ``server`` folder)::

    uv run python tests/data/capture_fr_impact_score.py
"""

import asyncio
import json
import sys
from pathlib import Path

# ── Set environment BEFORE importing api modules ────────────────────────────
SERVER_DIR = Path(__file__).parent.parent.parent
# Make the ``api`` package importable when running this script directly
# (Python adds the script's own directory to sys.path, not the server root).
sys.path.insert(0, str(SERVER_DIR))


import api.off as off  # noqa: E402
import api.types as types  # noqa: E402
from api.settings import get_settings  # noqa: E402

# The recipe to record, expressed with the same models the endpoint receives.
# Keep it in sync with the e2e scenario that will exercise the endpoint: the
# endpoint rejects the computation when OFF returns a different number of
# ingredients than the request had, so this must have as many ingredients as
# the e2e recipe reaches it with (the recorded ``parse_text`` fixture: 4
# ingredients). The ingredients are chosen to have a high ecobalyse coverage
# (>=90%), otherwise OFF skips the computation
# (``insufficient_ingredients_coverage``). The values are used regardless of
# the wording (the integration mock ignores the request).
RECIPE = [
    types.RecipeIngredientInput(
        id="i1",
        name="œuf",
        weight=120,
        codified_ingredient=types.CodifiedIngredient(id="en:egg", label="Egg", is_in_taxonomy=True),
        labels=[],
        origin=None,
    ),
    types.RecipeIngredientInput(
        id="i2",
        name="lait",
        weight=300,
        codified_ingredient=types.CodifiedIngredient(
            id="en:milk", label="Milk", is_in_taxonomy=True
        ),
        labels=[],
        origin=None,
    ),
    types.RecipeIngredientInput(
        id="i3",
        name="farine de blé",
        weight=100,
        codified_ingredient=types.CodifiedIngredient(
            id="en:wheat-flour", label="Wheat flour", is_in_taxonomy=True
        ),
        labels=[],
        origin=None,
    ),
    types.RecipeIngredientInput(
        id="i4",
        name="beurre",
        weight=30,
        codified_ingredient=types.CodifiedIngredient(
            id="en:butter", label="Butter", is_in_taxonomy=True
        ),
        labels=[],
        origin=None,
    ),
]

# Output path: next to this script.
OUTPUT_PATH = Path(__file__).parent / "fr_impact_score.json"


async def main() -> None:
    """Call OFF ``product_services`` for the recipe, and write the raw response."""
    settings = get_settings()
    if not (settings.off_user and settings.off_password):
        raise SystemExit(
            "Credentials are required by the product_services endpoint: set "
            "SCORE_MY_RECIPE_OFF_USER / SCORE_MY_RECIPE_OFF_PASSWORD "
            "(environment or server/.env)."
        )
    total_mass_g = sum(ingredient.weight for ingredient in RECIPE)
    print(f"Total mass sent to OFF: {total_mass_g} g\n")
    # Reuse the production function so the captured request is exactly the one
    # the endpoint sends (including the product quantity); only the response
    # writing is specific here.
    response, raw = await off.get_environmental_impact(RECIPE, total_mass_g)
    if response.errors:
        raise RuntimeError(f"OFF returned errors: {response.errors}")
    OUTPUT_PATH.write_text(
        json.dumps(raw, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Captured environmental impact -> {OUTPUT_PATH}")


if __name__ == "__main__":
    asyncio.run(main())
