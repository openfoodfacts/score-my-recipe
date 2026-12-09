#!/usr/bin/env python
"""Capture (or re-capture) the OpenFoodFacts environmental impact response.

This records the raw response of the OFF v3 ``PATCH /api/v3/product/test`` call
used by the french environmental impact score, so the integration-test backend
(``server/tests/integration_server.py``) can stub
``api.off.get_environmental_impact`` without hitting the network.

Run this script (network required) after editing ``RECIPE_TEXT`` below, or when
the OFF ecobalyse computation changes. The text is built here the same way the
business logic builds it (``api.fr_impact_score.build_ingredients_text``), from
an inline recipe, so the fixture stays consistent with the real pipeline.

Usage (from the ``server`` folder)::

    uv run python tests/data/capture_fr_impact_score.py
"""

import asyncio
import json
from pathlib import Path

import api.fr_impact_score as fr_impact_score
import api.off as off
import api.types as types

# The recipe to record, expressed with the same models the endpoint receives.
# Keep it in sync with the e2e scenario that will exercise the endpoint.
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
]

# The country and language the impact is computed for. Only France is supported
# by the FR impact score, so we capture it for France.
COUNTRY = "FR"
LANG = "en"

# Output path: next to this script.
OUTPUT_PATH = Path(__file__).parent / "fr_impact_score.json"


async def main() -> None:
    """Build the ingredient text, call OFF, and write the raw response."""
    text = await fr_impact_score.build_ingredients_text(RECIPE, LANG)
    print(f"Ingredient text sent to OFF:\n{text}\n")
    # We reuse the production function, so the captured request is exactly the
    # one the endpoint sends; only the response writing is specific here.
    response = await off.get_environmental_impact(text, LANG, COUNTRY)
    OUTPUT_PATH.write_text(
        json.dumps(response.model_dump(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Captured environmental impact -> {OUTPUT_PATH}")


if __name__ == "__main__":
    asyncio.run(main())
