"""Tests for the ``POST /v1/fr-impact-score`` HTTP endpoint."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

import api.exceptions as exceptions
import api.types as types
from api.api import app
from tests.helpers import (
    build_ingredient_dict,
    create_taxonomy,
    create_taxonomy_node,
    patch_ingredients_taxonomy,
    patch_language_check,
)

client = TestClient(app)


def _ingredients_taxonomy():
    """A minimal ingredients taxonomy so the response name lookup stays offline."""
    return create_taxonomy(
        {"en:egg": create_taxonomy_node("en:egg", names={"en": "Egg", "fr": "Œuf"})}
    )


@pytest.fixture(autouse=True)
def _accept_country():
    """Accept any country code, so the endpoint reaches the business logic.

    The country validity check normally hits the OFF countries taxonomy; here we
    make it always valid so each test can exercise a specific country rule.
    """

    async def _check(country: str) -> bool:
        return True

    with patch("api.checks.check_country_code", new_callable=AsyncMock, side_effect=_check):
        yield


def _off_response() -> tuple[types.OFFEnvironmentalImpactResponse, dict]:
    """A valid OFF environmental impact response, aligned with one ingredient."""
    impact = types.OFFEnvironmentalImpactResponse(
        product=types.OFFEnvironmentalImpactProduct(
            environmental_impact=types.OFFEnvironmentalImpact(
                ecs_per="100g",
                ecs_per_100g_or_100ml=102.67,
                ecs_per_product=2464.03,
                ecobalyse_response=types.OFFEnvironmentalImpactEcobalyseResponse(
                    composition=[
                        types.OFFEnvironmentalImpactComposition(
                            name="egg",
                            mass=1.2,
                            score=types.OFFEnvironmentalImpactCompositionScore(ecs=2062.9),
                        )
                    ],
                    score=types.OFFEnvironmentalImpactCompositionScore(ecs=2464.03),
                    stages=types.OFFEnvironmentalImpactStages(materials=2122.8),
                ),
            ),
            ingredients=[
                types.OFFEnvironmentalImpactIngredient(
                    id="en:egg",
                    is_in_taxonomy=1,
                    ecobalyse_id="direct-id",
                    ecobalyse_name="Direct",
                )
            ],
        )
    )
    return (impact, impact.model_dump(mode="json"))


def _payload(**extra) -> dict:
    payload = {
        "country": "FR",
        "ingredients": [build_ingredient_dict("i1", "egg", "en:egg")],
    }
    payload.update(extra)
    return payload


def test_happy_path_camel_case_and_response(agribalyse_index):
    """The endpoint returns the mapped score from a camelCase payload."""
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off,
        patch_ingredients_taxonomy(_ingredients_taxonomy()),
        patch_language_check(),
    ):
        mock_off.return_value = _off_response()
        response = client.post("/v1/fr-impact-score", json=_payload())

    assert response.status_code == 200
    body = response.json()
    assert body["ecsPerProduct"] == 2464.03
    assert body["ecsPer100gOr100ml"] == 102.67
    assert body["ecsPer"] == "100g"
    assert body["stages"]["materials"] == 2122.8
    assert body["composition"][0]["score"]["ecs"] == 2062.9
    assert body["ingredients"][0]["id"] == "i1"
    assert body["ingredients"][0]["taxonomyId"] == "en:egg"
    assert body["ingredients"][0]["ecobalyse"]["isProxy"] is False
    assert body["missingIngredientIds"] == []


def test_debug_field_absent_by_default(agribalyse_index):
    """Without ``debug``, the response ``debug`` field is null."""
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off,
        patch_ingredients_taxonomy(_ingredients_taxonomy()),
        patch_language_check(),
    ):
        mock_off.return_value = _off_response()
        response = client.post("/v1/fr-impact-score", json=_payload())

    assert response.status_code == 200
    assert response.json()["debug"] is None
    mock_off.assert_called_once()


def test_debug_field_contains_raw_response(agribalyse_index):
    """With ``debug``, the response has OFF's raw JSON."""
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off_raw,
        patch_ingredients_taxonomy(_ingredients_taxonomy()),
        patch_language_check(),
    ):
        data, raw = _off_response()
        mock_off_raw.return_value = (data, raw)
        response = client.post("/v1/fr-impact-score", json=_payload(debug=True))

    assert response.status_code == 200
    debug = response.json()["debug"]
    assert debug["offResponse"] == raw
    assert "offText" not in debug


def test_non_fr_country_is_rejected_422(agribalyse_index):
    """A non-FR country is a client error."""
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off,
        patch_language_check(),
    ):
        response = client.post("/v1/fr-impact-score", json=_payload(country="ES"))
    assert response.status_code == 422
    mock_off.assert_not_called()


def test_missing_country_is_rejected_422(agribalyse_index):
    """A missing country is rejected too."""
    payload = _payload()
    payload.pop("country")
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off,
        patch_language_check(),
    ):
        response = client.post("/v1/fr-impact-score", json=payload)
    assert response.status_code == 422
    mock_off.assert_not_called()


def test_skipped_computation_is_rejected_422(agribalyse_index):
    """A skipped computation returns 422 with the prefixed reason."""
    skipped = types.OFFEnvironmentalImpactResponse(
        product=types.OFFEnvironmentalImpactProduct(
            environmental_impact=types.OFFEnvironmentalImpact(
                ecobalyse_skipped=1,
                ecobalyse_skip_reason="insufficient_ingredients_coverage",
            ),
            ingredients=[
                types.OFFEnvironmentalImpactIngredient(id="en:egg", text="egg", is_in_taxonomy=1)
            ],
        )
    )
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off,
        patch_language_check(),
    ):
        mock_off.return_value = (skipped, skipped.model_dump(mode="json"))
        response = client.post("/v1/fr-impact-score", json=_payload())
    assert response.status_code == 422
    assert response.json()["detail"] == "could not compute: insufficient_ingredients_coverage"


def test_off_failure_is_502(agribalyse_index):
    """An OFF failure returns 502 with the error message."""
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off,
        patch_language_check(),
    ):
        mock_off.side_effect = exceptions.FrImpactOFFError("boom")
        response = client.post("/v1/fr-impact-score", json=_payload())
    assert response.status_code == 502
    assert response.json()["detail"] == "boom"


def test_parse_count_mismatch_is_422(agribalyse_index):
    """A different number of parsed ingredients returns a 422 parsing issue."""
    mismatch = types.OFFEnvironmentalImpactResponse(
        product=types.OFFEnvironmentalImpactProduct(
            environmental_impact=types.OFFEnvironmentalImpact(
                ecs_per="100g",
                ecs_per_100g_or_100ml=1.0,
                ecs_per_product=2.0,
                ecobalyse_response=types.OFFEnvironmentalImpactEcobalyseResponse(
                    score=types.OFFEnvironmentalImpactCompositionScore(ecs=2.0)
                ),
            ),
            ingredients=[
                types.OFFEnvironmentalImpactIngredient(id="en:egg", text="egg", is_in_taxonomy=1),
                types.OFFEnvironmentalImpactIngredient(id="en:milk", text="milk", is_in_taxonomy=1),
            ],
        )
    )
    with (
        patch("api.off.get_environmental_impact", new_callable=AsyncMock) as mock_off,
        patch_language_check(),
    ):
        mock_off.return_value = (mismatch, mismatch.model_dump(mode="json"))
        response = client.post("/v1/fr-impact-score", json=_payload())
    assert response.status_code == 422
    assert "expected 1 ingredients, got 2" in response.json()["detail"]


def test_openapi_documents_error_responses():
    """The generated contract declares both 422 shapes and the 502 response."""
    schema = app.openapi()
    responses = schema["paths"]["/v1/fr-impact-score"]["post"]["responses"]

    validation_schema = responses["422"]["content"]["application/json"]["schema"]
    assert [option["$ref"] for option in validation_schema["anyOf"]] == [
        "#/components/schemas/HTTPValidationError",
        "#/components/schemas/StrDetailError",
    ]
    assert (
        responses["502"]["content"]["application/json"]["schema"]["$ref"]
        == "#/components/schemas/StrDetailError"
    )
    # both error models are part of the components
    components = schema["components"]["schemas"]
    assert components["StrDetailError"]["properties"]["detail"]["type"] == "string"
    assert components["HTTPValidationError"]["properties"]["detail"]["type"] == "array"
