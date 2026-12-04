"""Tests for the note translation helpers applied at the API boundary."""

from unittest.mock import AsyncMock, patch

import pytest

import api.api_i18n as api_i18n
import api.i18n as i18n
import api.types as types
from tests.helpers import create_taxonomy, create_taxonomy_node


@pytest.fixture(autouse=True)
def _clear_i18n_cache():
    """Start every test from a cold cache, like the other i18n tests."""
    i18n.clear_cache()
    yield
    i18n.clear_cache()


@pytest.fixture
def taxonomies():
    """Patch every taxonomy used to localize note params with a tiny in-memory one.

    Origins, ingredients and labels resolve by id; the country resolver maps an
    ISO-2 code to a country-origin id through ``origins_by_country_code``.
    """
    origins = create_taxonomy(
        {
            "en:france": create_taxonomy_node(
                "en:france",
                names={"en": "France", "fr": "France"},
                properties={"country_code_2": {"en": "fr"}},
            ),
        }
    )
    ingredients = create_taxonomy(
        {"en:apple": create_taxonomy_node("en:apple", names={"en": "Apple", "fr": "Pomme"})}
    )
    labels = create_taxonomy(
        {"en:eu-organic": create_taxonomy_node("en:eu-organic", names={"en": "EU Organic"})}
    )
    with (
        patch("api.off.get_origins_taxonomy", new_callable=AsyncMock, return_value=origins),
        patch("api.off.get_ingredients_taxonomy", new_callable=AsyncMock, return_value=ingredients),
        patch("api.off.get_labels_taxonomy", new_callable=AsyncMock, return_value=labels),
    ):
        # the resolvers are cached per (lang, id): start each test cold
        from api import off

        for resolver in (
            off.localized_origin_label,
            off.localized_ingredient_label,
            off.localized_label_label,
            off.localized_country_label,
            off.origins_by_country_code,
        ):
            resolver.cache_clear()
        yield
        for resolver in (
            off.localized_origin_label,
            off.localized_ingredient_label,
            off.localized_label_label,
            off.localized_country_label,
            off.origins_by_country_code,
        ):
            resolver.cache_clear()


@pytest.mark.asyncio
async def test_translate_notes_fills_template_and_message_in_place(taxonomies):
    """The computation only sets ``id`` and ``params``; the helper fills the rest."""
    note = types.Note(id="notes.epi.not_found", params={"origin_id": "en:france"})
    notes = await api_i18n.translate_notes([note], "en")

    assert notes == [note]
    assert note.icu_template is not None
    assert "{origin}" in note.icu_template
    assert note.message is not None
    # the id is replaced by the localized label, the raw id is kept under ``origin_id``
    assert note.message == (
        "EPI modifier: EPI score for origin France not found, defaulting to world"
    )
    assert note.params == {"origin": "France", "origin_id": "en:france"}


@pytest.mark.asyncio
async def test_translate_notes_localizes_params_in_requested_language(taxonomies):
    """The label added to the params uses the request language."""
    note = types.Note(id="notes.label_restricted", params={"ingredient_id": "en:apple"})
    await api_i18n.translate_notes([note], "fr")

    assert note.params["ingredient"] == "Pomme"
    assert note.params["ingredient_id"] == "en:apple"


@pytest.mark.asyncio
async def test_translate_notes_falls_back_to_raw_id_when_unknown(taxonomies):
    """An id missing from the taxonomy is used as its own label, so the note renders."""
    note = types.Note(id="notes.epi.not_found", params={"origin_id": "en:atlantis"})
    await api_i18n.translate_notes([note], "en")

    assert note.params == {"origin": "en:atlantis", "origin_id": "en:atlantis"}
    assert "en:atlantis" in (note.message or "")


@pytest.mark.asyncio
async def test_translate_notes_leaves_unknown_params_untouched(taxonomies):
    """Params that are not ``<name>_id`` (row numbers, free text) are not localized."""
    note = types.Note(id="notes.dropped_origins", params={"origins": "en:france,en:italy"})
    await api_i18n.translate_notes([note], "en")

    assert note.params == {"origins": "en:france,en:italy"}


@pytest.mark.asyncio
async def test_translate_notes_uses_the_requested_language(taxonomies):
    """The same note id is rendered in French for ``lang="fr"``."""
    note = types.Note(id="notes.epi.no_origin")
    await api_i18n.translate_notes([note], "fr")

    assert note.message is not None
    assert "aucune origine" in note.message
    assert note.icu_template is not None
    assert "aucune origine" in note.icu_template


@pytest.mark.asyncio
async def test_translate_notes_passes_none_through():
    """``None`` (no notes) stays ``None`` rather than becoming an empty list."""
    assert await api_i18n.translate_notes(None, "en") is None


@pytest.mark.asyncio
async def test_translate_notes_handles_empty_list():
    """An empty list is returned unchanged."""
    assert await api_i18n.translate_notes([], "fr") == []


@pytest.mark.asyncio
async def test_translate_ingredients_notes_translates_every_note(taxonomies):
    """All notes of every ingredient are translated, keys are preserved."""
    ingredients_notes = {
        "i1": [types.Note(id="notes.epi.no_origin")],
        "i2": [
            types.Note(id="notes.epi.not_found", params={"origin_id": "en:france"}),
            types.Note(id="notes.epi.no_origin"),
        ],
    }
    result = await api_i18n.translate_ingredients_notes(ingredients_notes, "fr")

    assert result is not None
    assert set(result) == {"i1", "i2"}
    for notes in result.values():
        for note in notes:
            assert note.icu_template is not None
            assert note.message is not None
    assert result["i1"][0].message is not None
    assert "aucune origine" in result["i1"][0].message


@pytest.mark.asyncio
async def test_translate_ingredients_notes_passes_none_through():
    """No ingredients notes -> ``None`` (the response field stays null)."""
    assert await api_i18n.translate_ingredients_notes(None, "fr") is None


@pytest.mark.asyncio
async def test_translate_ingredients_translates_parsed_ingredient_notes(taxonomies):
    """Parsed ingredients get their notes translated in place."""
    ingredient = types.RecipeIngredient(
        name="apple",
        codified_ingredient=types.CodifiedIngredient(
            id="en:apple", label="Apple", is_in_taxonomy=True
        ),
        notes=[types.Note(id="notes.epi.no_origin")],
    )
    await api_i18n.translate_ingredients([ingredient], "fr")

    assert ingredient.notes is not None
    assert ingredient.notes[0].message is not None
    assert "aucune origine" in ingredient.notes[0].message


@pytest.mark.asyncio
async def test_translate_green_score_translates_recipe_and_ingredient_notes(taxonomies):
    """Both note collections of the green-score response are translated, response returned."""
    response = types.GreenScoreResponse(
        notes=[types.Note(id="notes.epi.no_origin")],
        ingredients_notes={
            "i1": [types.Note(id="notes.epi.not_found", params={"origin_id": "en:france"})]
        },
        ingredients=[],
    )
    result = await api_i18n.translate_green_score(response, "fr")

    assert result is response
    assert result.notes is not None
    assert result.notes[0].message is not None
    assert "aucune origine" in result.notes[0].message
    assert result.ingredients_notes is not None
    assert result.ingredients_notes["i1"][0].message is not None
    # the origin id is replaced by the localized label in the rendered message
    assert "France" in result.ingredients_notes["i1"][0].message
    assert "en:france" not in result.ingredients_notes["i1"][0].message


@pytest.mark.asyncio
async def test_translate_green_score_keeps_none_note_fields():
    """A response without notes (no scorable ingredient) keeps null note fields."""
    response = types.GreenScoreResponse(ingredients=[])
    result = await api_i18n.translate_green_score(response, "fr")

    assert result.notes is None
    assert result.ingredients_notes is None
