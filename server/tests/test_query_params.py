"""Tests for accepting camelCase and snake_case query parameters.

The frontend sends camelCase query parameters (``includeSynonyms``),
existing callers use snake_case ones (``include_synonyms``);
both must reach the same API field (see ``api/query_params.py``).
"""

import pytest
from fastapi.testclient import TestClient

from api.api import app
from tests.helpers import (
    patch_ingredients_taxonomy,
    patch_language_check,
    patch_units_taxonomy,
)
from tests.test_convert_to_g import _build_ingredients_taxonomy, _build_units_taxonomy
from tests.test_suggest_scored_ingredient_api import build_taxonomy
from tests.test_get_countries import mock_countries_taxonomy  # noqa: F401

client = TestClient(app)


@pytest.fixture
def mock_taxonomies():
    """Mock the units and ingredients taxonomies, like the convert-quantity tests."""
    with (
        patch_units_taxonomy(_build_units_taxonomy()),
        patch_ingredients_taxonomy(_build_ingredients_taxonomy()),
    ):
        yield


@pytest.mark.parametrize("ingredient_param", ["ingredient_id", "ingredientId"])
def test_convert_quantity_accepts_both_spellings(mock_taxonomies, ingredient_param):
    """``ingredientId`` populates ``ingredient_id`` for convert-quantity."""
    response = client.get(
        "/v1/convert-quantity",
        params={"value": 3, "unit": "item", ingredient_param: "en:egg"},
    )
    assert response.status_code == 200
    assert response.json()["quantityG"] == pytest.approx(150)


def test_convert_quantity_camel_case_ingredient_is_required_for_volume():
    """The camelCase ingredient is actually used: volume conversion resolves it."""
    without_ingredient = client.get("/v1/convert-quantity", params={"value": 200, "unit": "en:cup"})
    with_ingredient = client.get(
        "/v1/convert-quantity",
        params={"value": 200, "unit": "en:cup", "ingredientId": "en:milk"},
    )
    assert without_ingredient.status_code == 422
    assert with_ingredient.status_code == 200


@pytest.mark.parametrize("synonyms_param", ["include_synonyms", "includeSynonyms"])
def test_taxonomy_endpoint_accepts_both_spellings(mock_countries_taxonomy, synonyms_param):  # noqa: F811
    """Taxonomy endpoints accept camelCase and snake_case boolean parameters."""
    response = client.get("/v1/countries", params={"lang": "en", synonyms_param: "true"})
    assert response.status_code == 200
    countries = response.json()["countries"]
    assert all("synonyms" in country for country in countries)


@pytest.mark.parametrize("taxonomy_param", ["taxonomy_id", "taxonomyId"])
def test_suggest_scored_ingredient_accepts_both_spellings(taxonomy_param, agribalyse_index):
    """The camelCase ``taxonomyId`` selects the taxonomy like ``taxonomy_id``."""
    tax = build_taxonomy(
        {"en:fruit": {"name": {"en": "Fruit"}, "agribalyse_food_code": {"en": "10001"}}}
    )
    with patch_ingredients_taxonomy(tax), patch_language_check():
        response = client.get(
            "/v1/suggest-scored-ingredient",
            params={"lang": "en", taxonomy_param: "en:fruit"},
        )
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["ingredients"]] == ["en:fruit"]


def test_camel_case_parameters_are_documented():
    """The OpenAPI schema documents the camelCase and snake_case spellings."""
    parameters = app.openapi()["paths"]["/v1/convert-quantity"]["get"]["parameters"]
    names = {parameter["name"] for parameter in parameters}
    assert {"value", "unit", "ingredient_id", "ingredientId"} <= names
    camel_parameter = next(p for p in parameters if p["name"] == "ingredientId")
    assert camel_parameter["deprecated"] is True
