"""Tests for ``TaxonomyItem`` and ``CodifiedIngredient`` and their validators.

A ``TaxonomyItem`` whose ``id`` is ``None`` is a free-text entry: it is, by
definition, not resolved to a taxonomy node, so it must not be flagged
``is_in_taxonomy=True``. This is enforced by a model validator.

A ``CodifiedIngredient`` (an ingredient's "environment match")
is stricter still: it always designates a real taxonomy node,
and "no match" is expressed by the field being ``None``,
never by a free-text item.
"""

import pytest
from pydantic_core import ValidationError

from api import types


def test_free_text_entry_is_valid_when_not_in_taxonomy():
    """A null id with is_in_taxonomy=False (a free-text entry) is accepted."""
    item = types.TaxonomyItem(id=None, label="custom", is_in_taxonomy=False)
    assert item.id is None
    assert item.is_in_taxonomy is False


def test_taxonomy_entry_is_valid_when_in_taxonomy():
    """A real taxonomy id with is_in_taxonomy=True is accepted."""
    item = types.TaxonomyItem(id="en:apple", label="Apple", is_in_taxonomy=True)
    assert item.id == "en:apple"


def test_id_present_but_not_in_taxonomy_is_valid():
    """An id may be present while is_in_taxonomy is false (resolved id, custom flag)."""
    item = types.TaxonomyItem(id="en:apple", label="Apple", is_in_taxonomy=False)
    assert item.is_in_taxonomy is False


def test_null_id_with_in_taxonomy_is_rejected():
    """A null id flagged as in-taxonomy violates the consistency rule."""
    with pytest.raises(ValidationError) as exc_info:
        types.TaxonomyItem(id=None, label="custom", is_in_taxonomy=True)
    assert "is_in_taxonomy" in str(exc_info.value)


def _green_score_payload(codified_ingredient) -> dict:
    """Build a minimal camelCase green-score payload with one ingredient."""
    return {
        "ingredients": [
            {
                "id": "i1",
                "name": "custom",
                "weight": 100,
                "codifiedIngredient": codified_ingredient,
                "labels": [],
                "isFreshPlant": False,
                "isInSeason": False,
                "origin": None,
            }
        ]
    }


def test_codified_ingredient_requires_an_id():
    """A match is always a real taxonomy node: a null id is rejected.

    Validated from a raw payload so the ``Optional`` parent still accepts the
    value at type-check time while the model rejects it at runtime.
    """
    with pytest.raises(ValidationError):
        types.CodifiedIngredient.model_validate(
            {"id": None, "label": "custom", "isInTaxonomy": False}
        )


def test_codified_ingredient_requires_in_taxonomy():
    """A match must be flagged as coming from the taxonomy."""
    with pytest.raises(ValidationError) as exc_info:
        types.CodifiedIngredient(id="en:apple", label="Apple", is_in_taxonomy=False)
    assert "is_in_taxonomy" in str(exc_info.value)


def test_green_score_request_accepts_a_missing_match():
    """An unmatched ingredient sends ``codifiedIngredient: null``.

    This is how the frontend expresses "the user did not resolve this
    ingredient": no free-text item can masquerade as a match.
    """
    request = types.GreenScoreRequest.model_validate(_green_score_payload(None))
    assert request.ingredients[0].codified_ingredient is None


def test_green_score_request_rejects_a_free_text_match():
    """A request body whose codified ingredient is a free-text entry is rejected."""
    with pytest.raises(ValidationError):
        types.GreenScoreRequest.model_validate(
            _green_score_payload({"id": None, "label": "custom", "isInTaxonomy": False})
        )
