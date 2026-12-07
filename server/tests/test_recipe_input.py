"""Tests for the :data:`api.types.RecipeInput` validation rules.

The green-score computation correlates per-ingredient results back to the input rows
by ingredient id, so :data:`api.types.RecipeInput` enforces that ids are unique.
"""

import pytest
from pydantic import TypeAdapter, ValidationError

from api import types
from tests.helpers import build_ingredient_obj


def _validate(ingredients: list[types.RecipeIngredientInput]) -> None:
    """Validate a list of ingredients against the ``RecipeInput`` alias."""
    TypeAdapter(types.RecipeInput).validate_python(ingredients)


def test_unique_ids_accepted():
    _validate([build_ingredient_obj("i1", "apple"), build_ingredient_obj("i2", "pear")])


def test_empty_recipe_accepted():
    _validate([])


def test_duplicate_ids_rejected():
    with pytest.raises(ValidationError, match="Duplicate ingredient ids: i1"):
        _validate([build_ingredient_obj("i1", "apple"), build_ingredient_obj("i1", "pear")])


def test_each_duplicate_reported_once():
    with pytest.raises(ValidationError) as exc_info:
        _validate(
            [
                build_ingredient_obj("i1", "apple"),
                build_ingredient_obj("i2", "pear"),
                build_ingredient_obj("i1", "plum"),
                build_ingredient_obj("i1", "fig"),
                build_ingredient_obj("i2", "kiwi"),
            ]
        )
    assert "Duplicate ingredient ids: i1, i2" in str(exc_info.value)


def test_green_score_request_rejects_duplicate_ids():
    """The rule is enforced at the request boundary, not only on the alias."""
    with pytest.raises(ValidationError, match="Duplicate ingredient ids"):
        types.GreenScoreRequest(
            ingredients=[build_ingredient_obj("i1", "apple"), build_ingredient_obj("i1", "pear")]
        )


def test_green_score_request_accepts_unique_ids():
    request = types.GreenScoreRequest(
        ingredients=[build_ingredient_obj("i1", "apple"), build_ingredient_obj("i2", "pear")]
    )
    assert [ing.id for ing in request.ingredients] == ["i1", "i2"]
