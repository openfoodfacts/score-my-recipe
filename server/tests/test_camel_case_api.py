"""The HTTP API speaks camelCase, and still accepts snake_case input.

Every model in :mod:`api.types` derives from :class:`api.types.CamelModel`,
so responses (and JSON bodies) use camelCase keys. ``populate_by_name`` keeps
snake_case accepted on input for backward compatibility. These tests pin both
sides of that contract on representative endpoints, so a future model that
forgets the base class (or drops ``populate_by_name``) is caught.
"""

from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

from api.api import app
from api import types
from tests.helpers import (
    build_ingredient_dict,
    create_taxonomy,
    create_taxonomy_node,
    patch_ingredients_taxonomy,
)

client = TestClient(app)


def test_parse_text_response_uses_camel_case():
    """Multi-word fields of a parsed ingredient are camelCase in the response."""
    parsed = types.RecipeIngredient(
        name="apple",
        codified_ingredient=types.CodifiedIngredient(
            id="en:apple", label="Apple", is_in_taxonomy=True
        ),
        quantity_g=150.0,
        quantity_value=1.5,
        is_in_season=True,
        is_fresh_plant=True,
    )
    with patch("api.recipes.parse_text", new=AsyncMock(return_value=[parsed])):
        response = client.post("/v1/parse_text", json={"text": "apple", "lang": "en"})

    assert response.status_code == 200
    ingredient = response.json()["ingredients"][0]
    assert ingredient["quantityG"] == 150.0
    assert ingredient["quantityValue"] == 1.5
    assert ingredient["isInSeason"] is True
    assert ingredient["isFreshPlant"] is True
    # the nested codified ingredient is camelCase too
    assert ingredient["codifiedIngredient"]["isInTaxonomy"] is True
    # and no snake_case leaks through
    assert "quantity_g" not in ingredient
    assert "is_in_season" not in ingredient


def test_note_embedded_in_params_keeps_camel_case_template():
    """A note re-serialized inside an ``Any`` param still uses ``icuTemplate``.

    ``Note.params`` is a ``dict[str, Any]``: a nested ``Note`` there is reached
    by the plain ``Any`` serializer, which would otherwise keep ``icu_template``.
    """
    inner = types.Note(id="inner", icu_template="template {x}", params={"x": "1"})
    outer = types.Note(id="outer", params={"nested": inner})

    # FastAPI dumps response models with by_alias=True: the outer note is fine,
    # the nested one (reached through the plain ``Any`` serializer) must be too.
    dumped = outer.model_dump(by_alias=True, mode="json")

    # the nested note, serialized through ``Any``, still uses the alias
    assert dumped["params"]["nested"]["icuTemplate"] == "template {x}"
    assert "icu_template" not in dumped["params"]["nested"]


def test_unknown_taxonomy_item_rejects_snake_and_camel_consistently():
    """``populate_by_name`` accepts both spellings for the same field."""
    from_snake = types.TaxonomyItem(id="en:apple", label="Apple", is_in_taxonomy=True)
    from_camel = types.TaxonomyItem.model_validate(
        {"id": "en:apple", "label": "Apple", "isInTaxonomy": True}
    )
    assert from_snake == from_camel
    assert from_camel.is_in_taxonomy is True


def test_green_score_accepts_snake_case_input(agribalyse_index):
    """The green-score body still accepts ``codified_ingredient`` (snake_case).

    ``populate_by_name=True`` keeps the Python field names accepted on input,
    so older clients that send snake_case keep working.
    """
    taxonomy = create_taxonomy(
        {
            "en:apple": create_taxonomy_node(
                "en:apple", properties={"agribalyse_food_code": {"en": "10001"}}
            )
        }
    )
    camel_ingredient = build_ingredient_dict("i1", "apple", "en:apple")
    snake_ingredient = {
        "id": "i1",
        "name": "apple",
        "weight": 100,
        "codified_ingredient": {
            "id": "en:apple",
            "label": "apple",
            "isInTaxonomy": True,
        },
        "labels": [],
        "is_fresh_plant": False,
        "is_in_season": False,
        "origin": None,
    }
    assert snake_ingredient["codified_ingredient"] == camel_ingredient["codifiedIngredient"]

    with patch_ingredients_taxonomy(taxonomy):
        camel_response = client.post("/v1/green-score", json={"ingredients": [camel_ingredient]})
        snake_response = client.post("/v1/green-score", json={"ingredients": [snake_ingredient]})

    assert camel_response.status_code == 200
    assert snake_response.status_code == 200
    # both spellings produce the same score
    assert snake_response.json()["numericScore"] == camel_response.json()["numericScore"]


def test_convert_quantity_response_uses_camel_case():
    """The convert-quantity response key is ``quantityG``."""
    with patch("api.units.convert_to_g", new=AsyncMock(return_value=2000.0)):
        response = client.get("/v1/convert-quantity", params={"value": 2, "unit": "xx:kg"})

    assert response.status_code == 200
    assert response.json() == {"quantityG": 2000.0}
