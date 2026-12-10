"""Tests for the french environmental impact score business logic.

These tests exercise the text building, the OFF response mapping and the
request-level rules (country, skip, parse count) without any network call: the
OFF call is replaced by an inline response built with the same models the
production code consumes.
"""

import pytest

import api.exceptions as exceptions
import api.fr_impact_score as fr_impact_score
import api.types as types
from tests.helpers import (
    build_ingredient_obj,
    create_taxonomy,
    create_taxonomy_node,
    patch_ingredients_taxonomy,
    patch_labels_taxonomy,
    patch_origins_taxonomy,
)


def _ingredients_taxonomy():
    """A small ingredients taxonomy with english and french names."""
    return create_taxonomy(
        {
            "en:apple": create_taxonomy_node("en:apple", names={"en": "Apple", "fr": "Pomme"}),
            "en:egg": create_taxonomy_node("en:egg", names={"en": "Egg", "fr": "Œuf"}),
        }
    )


def _origins_taxonomy():
    return create_taxonomy(
        {"en:france": create_taxonomy_node("en:france", names={"en": "France", "fr": "France"})}
    )


def _labels_taxonomy():
    return create_taxonomy(
        {
            "en:organic": create_taxonomy_node("en:organic", names={"en": "Organic", "fr": "Bio"}),
            "en:vegan": create_taxonomy_node("en:vegan", names={"en": "Vegan", "fr": "Végan"}),
        }
    )


# --- text language ------------------------------------------------------------


@pytest.mark.parametrize(
    "lang,expected",
    [
        (None, "en"),
        ("en", "en"),
        ("en-US", "en"),
        ("fr", "fr"),
        ("fr-FR", "fr"),
        ("fr_FR", "fr"),
        ("es", "en"),
    ],
)
def test_text_language(lang, expected):
    """Only french uses french, every other language uses english."""
    assert fr_impact_score.text_language(lang) == expected


# --- ingredient text building -------------------------------------------------


@pytest.mark.asyncio
async def test_build_ingredient_line_english_full():
    """Every part (name, origin, weight, labels) is present, in english."""
    ingredient = build_ingredient_obj(
        "i1",
        "my apple",
        taxonomy_id="en:apple",
        weight=150.0,
        origin="en:france",
        labels=["en:organic", "en:vegan"],
    )
    with (
        patch_ingredients_taxonomy(_ingredients_taxonomy()),
        patch_origins_taxonomy(_origins_taxonomy()),
        patch_labels_taxonomy(_labels_taxonomy()),
    ):
        line = await fr_impact_score.build_ingredient_line(ingredient, "en")
    # Exact string equality, not a substring match.
    assert line == "Apple (origin: France) 150.0 g Organic Vegan"


@pytest.mark.asyncio
async def test_build_ingredient_line_french_uses_origine_and_french_names():
    """French re-resolves names and uses "origine"."""
    ingredient = build_ingredient_obj(
        "i1",
        "ma pomme",
        taxonomy_id="en:apple",
        weight=150.0,
        origin="en:france",
        labels=["en:organic"],
    )
    with (
        patch_ingredients_taxonomy(_ingredients_taxonomy()),
        patch_origins_taxonomy(_origins_taxonomy()),
        patch_labels_taxonomy(_labels_taxonomy()),
    ):
        line = await fr_impact_score.build_ingredient_line(ingredient, "fr")
    assert line == "Pomme (origine: France) 150.0 g Bio"


@pytest.mark.asyncio
async def test_build_ingredient_line_no_origin_no_labels():
    """Origin and labels parts are omitted when absent."""
    ingredient = build_ingredient_obj("i1", "apple", taxonomy_id="en:apple", weight=100.0)
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        line = await fr_impact_score.build_ingredient_line(ingredient, "en")
    assert line == "Apple 100.0 g"


@pytest.mark.asyncio
async def test_build_ingredient_line_free_text_uses_name():
    """An ingredient without a taxonomy match uses its free-text name as-is."""
    ingredient = build_ingredient_obj("i1", "pommes de grand-mère", taxonomy_id=None, weight=50.0)
    line = await fr_impact_score.build_ingredient_line(ingredient, "en")
    assert line == "pommes de grand-mère 50.0 g"


@pytest.mark.asyncio
async def test_build_ingredient_line_free_text_origin_and_label_use_input_labels():
    """Free-text origin/label (no id) fall back to their own labels."""
    ingredient = build_ingredient_obj(
        "i1",
        "apple",
        taxonomy_id="en:apple",
        weight=100.0,
    )
    ingredient.origin = types.TaxonomyItem(id=None, label="Bretagne", is_in_taxonomy=False)
    ingredient.labels = [types.TaxonomyItem(id=None, label="maison", is_in_taxonomy=False)]
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        line = await fr_impact_score.build_ingredient_line(ingredient, "en")
    assert line == "Apple (origin: Bretagne) 100.0 g maison"


@pytest.mark.asyncio
async def test_build_ingredients_text_joins_lines_with_single_newline():
    """Lines are separated by a single newline, with no trailing space."""
    recipe = [
        build_ingredient_obj("i1", "apple", taxonomy_id="en:apple", weight=100.0),
        build_ingredient_obj("i2", "egg", taxonomy_id="en:egg", weight=50.0),
    ]
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        text = await fr_impact_score.build_ingredients_text(recipe, "en")
    assert text == "Apple 100.0 g\nEgg 50.0 g"


def test_build_quantity_sums_weights_in_grams():
    """The quantity is the sum of ingredient grams, as ``"<n> g"`` (no trailing zeros)."""
    recipe = [
        build_ingredient_obj("i1", "apple", taxonomy_id="en:apple", weight=100.0),
        build_ingredient_obj("i2", "egg", taxonomy_id="en:egg", weight=50.0),
    ]
    assert fr_impact_score.build_quantity(recipe) == "150 g"


def test_build_quantity_keeps_fractional_grams():
    """Fractional weights are summed and kept without trailing zeros."""
    recipe = [
        build_ingredient_obj("i1", "apple", taxonomy_id="en:apple", weight=100.5),
        build_ingredient_obj("i2", "egg", taxonomy_id="en:egg", weight=0.25),
    ]
    assert fr_impact_score.build_quantity(recipe) == "100.75 g"


# --- ecobalyse match ----------------------------------------------------------


def _off_ingredient(**kwargs) -> types.OFFEnvironmentalImpactIngredient:
    return types.OFFEnvironmentalImpactIngredient(id="en:egg", text="egg", **kwargs)


def test_ecobalyse_match_direct():
    """A direct ecobalyse id wins and is not a proxy."""
    match = fr_impact_score.ecobalyse_match(
        _off_ingredient(ecobalyse_id="direct-id", ecobalyse_name="Direct")
    )
    assert match == types.FrImpactEcobalyse(id="direct-id", name="Direct", is_proxy=False)


def test_ecobalyse_match_proxy():
    """A proxy match uses the proxy id and name, flagged as proxy."""
    match = fr_impact_score.ecobalyse_match(
        _off_ingredient(ecobalyse_proxy_id="proxy-id", ecobalyse_proxy_name="Proxy")
    )
    assert match == types.FrImpactEcobalyse(id="proxy-id", name="Proxy", is_proxy=True)


def test_ecobalyse_match_direct_wins_over_proxy():
    """When both ids exist, the direct id wins."""
    match = fr_impact_score.ecobalyse_match(
        _off_ingredient(
            ecobalyse_id="direct-id",
            ecobalyse_name="Direct",
            ecobalyse_proxy_id="proxy-id",
            ecobalyse_proxy_name="Proxy",
        )
    )
    assert match is not None
    assert match.is_proxy is False
    assert match.id == "direct-id"


def test_ecobalyse_match_none():
    """Neither id means the ingredient is not scored."""
    assert fr_impact_score.ecobalyse_match(_off_ingredient()) is None


# --- response mapping ---------------------------------------------------------


def _impact(*, skipped=None, reason=None, composition=None):
    """Build an OFF environmental impact with a small composition and stages."""
    return types.OFFEnvironmentalImpact(
        ecs_per="100g",
        ecs_per_100g_or_100ml=102.67,
        ecs_per_product=2464.03,
        ecobalyse_skipped=skipped,
        ecobalyse_skip_reason=reason,
        ecobalyse_response=types.OFFEnvironmentalImpactEcobalyseResponse(
            composition=composition
            if composition is not None
            else [
                types.OFFEnvironmentalImpactComposition(
                    name="egg",
                    mass=1.2,
                    score=types.OFFEnvironmentalImpactCompositionScore(ecs=2062.9),
                ),
                # an entry without a score is skipped
                types.OFFEnvironmentalImpactComposition(name="water", mass=0.1),
            ],
            score=types.OFFEnvironmentalImpactCompositionScore(ecs=2464.03),
            stages=types.OFFEnvironmentalImpactStages(
                materials=2122.8, transports=337.419, end_of_life=0
            ),
        ),
    )


def test_build_response_maps_scores_stages_composition_and_ingredients():
    """The response maps scores, stages, composition and aligns ingredients by index."""
    recipe = [
        build_ingredient_obj("i1", "egg", taxonomy_id="en:egg", weight=120.0),
        build_ingredient_obj("i2", "mystery", taxonomy_id=None, weight=10.0),
    ]
    off_ingredients = [
        types.OFFEnvironmentalImpactIngredient(
            id="en:egg",
            text="egg",
            is_in_taxonomy=1,
            ecobalyse_id="direct-id",
            ecobalyse_name="Direct",
        ),
        # not in taxonomy, no ecobalyse match
        types.OFFEnvironmentalImpactIngredient(id="en:unknown", text="mystery", is_in_taxonomy=0),
    ]
    response = fr_impact_score.build_response(recipe, off_ingredients, _impact())

    assert response.ecs_per_product == 2464.03
    assert response.ecs_per_100g_or_100ml == 102.67
    assert response.ecs_per == "100g"
    # stages are mapped and camelCased at the wire level
    assert response.stages.materials == 2122.8
    assert response.stages.end_of_life == 0
    # composition keeps only entries with a score
    assert [item.name for item in response.composition] == ["egg"]
    assert response.composition[0].score.ecs == 2062.9
    # ingredients reuse the request line ids
    assert [ing.id for ing in response.ingredients] == ["i1", "i2"]
    assert response.ingredients[0].taxonomy_id == "en:egg"
    assert response.ingredients[1].taxonomy_id is None
    assert response.ingredients[1].ecobalyse is None
    # only the unmatched ingredient is missing
    assert response.missing_ingredient_ids == ["i2"]


def test_build_response_camel_cases_the_wire_keys():
    """The serialized response uses camelCase keys (frontend contract)."""
    recipe = [build_ingredient_obj("i1", "egg", taxonomy_id="en:egg", weight=120.0)]
    off_ingredients = [
        types.OFFEnvironmentalImpactIngredient(
            id="en:egg", text="egg", is_in_taxonomy=1, ecobalyse_id="direct-id", ecobalyse_name="D"
        )
    ]
    response = fr_impact_score.build_response(recipe, off_ingredients, _impact())
    data = response.model_dump(by_alias=True)
    assert data["ecsPerProduct"] == 2464.03
    assert data["ecsPer100gOr100ml"] == 102.67
    assert data["stages"]["endOfLife"] == 0
    assert data["ingredients"][0]["taxonomyId"] == "en:egg"
    assert data["ingredients"][0]["ecobalyse"]["isProxy"] is False
    assert data["missingIngredientIds"] == []


# --- compute_fr_impact_score --------------------------------------------------


def _request(country="FR", lang="en", ingredients=None, debug=False) -> types.FrImpactScoreRequest:
    return types.FrImpactScoreRequest(
        country=country,
        lang=lang,
        debug=debug,
        ingredients=ingredients
        or [build_ingredient_obj("i1", "egg", taxonomy_id="en:egg", weight=120.0)],
    )


def _off_response(impact, ingredients) -> types.OFFEnvironmentalImpactResponse:
    return types.OFFEnvironmentalImpactResponse(
        product=types.OFFEnvironmentalImpactProduct(
            environmental_impact=impact, ingredients=ingredients
        )
    )


async def _noop(*args, **kwargs):
    raise AssertionError("OFF should not be called")


@pytest.mark.asyncio
async def test_compute_rejects_unsupported_country():
    """Only France is supported; another country is a client error."""
    with pytest.raises(exceptions.FrImpactUnsupportedCountryError):
        await fr_impact_score.compute_fr_impact_score(_request(country="ES"))


@pytest.mark.asyncio
async def test_compute_rejects_missing_country():
    """A missing country is rejected too."""
    with pytest.raises(exceptions.FrImpactUnsupportedCountryError):
        await fr_impact_score.compute_fr_impact_score(_request(country=None))


@pytest.mark.asyncio
async def test_compute_raises_on_skipped(monkeypatch):
    """A skipped computation raises with OFF's reason."""
    off_ingredients = [
        types.OFFEnvironmentalImpactIngredient(id="en:egg", text="egg", is_in_taxonomy=1)
    ]
    impact = types.OFFEnvironmentalImpact(ecobalyse_skipped=1, ecobalyse_skip_reason="too_little")

    async def fake_call(text, lang, country, quantity):
        return _off_response(impact, off_ingredients)

    monkeypatch.setattr(fr_impact_score.off, "get_environmental_impact", fake_call)
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        with pytest.raises(exceptions.FrImpactSkippedError) as exc:
            await fr_impact_score.compute_fr_impact_score(_request())
    assert exc.value.reason == "too_little"
    assert "could not compute: too_little" in str(exc.value)


@pytest.mark.asyncio
async def test_compute_raises_parse_error_on_count_mismatch(monkeypatch):
    """A different number of parsed ingredients is a parsing issue."""
    off_ingredients = [
        types.OFFEnvironmentalImpactIngredient(id="en:egg", text="egg", is_in_taxonomy=1),
        types.OFFEnvironmentalImpactIngredient(id="en:apple", text="apple", is_in_taxonomy=1),
    ]

    async def fake_call(text, lang, country, quantity):
        return _off_response(_impact(), off_ingredients)

    monkeypatch.setattr(fr_impact_score.off, "get_environmental_impact", fake_call)
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        with pytest.raises(exceptions.FrImpactParseError) as exc:
            await fr_impact_score.compute_fr_impact_score(_request())
    assert exc.value.expected == 1
    assert exc.value.actual == 2


@pytest.mark.asyncio
async def test_compute_raises_off_error_when_response_is_missing(monkeypatch):
    """A response without ecobalyse_response is an upstream failure."""
    off_ingredients = [
        types.OFFEnvironmentalImpactIngredient(id="en:egg", text="egg", is_in_taxonomy=1)
    ]
    impact = types.OFFEnvironmentalImpact(ecs_per="100g")

    async def fake_call(text, lang, country, quantity):
        return _off_response(impact, off_ingredients)

    monkeypatch.setattr(fr_impact_score.off, "get_environmental_impact", fake_call)
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        with pytest.raises(exceptions.FrImpactOFFError):
            await fr_impact_score.compute_fr_impact_score(_request())


@pytest.mark.asyncio
async def test_compute_happy_path(monkeypatch):
    """A valid response is mapped, and the text is built in the request language."""
    seen = {}

    async def fake_call(text, lang, country, quantity):
        seen["text"] = text
        seen["lang"] = lang
        seen["country"] = country
        seen["quantity"] = quantity
        off_ingredients = [
            types.OFFEnvironmentalImpactIngredient(
                id="en:egg",
                text="egg",
                is_in_taxonomy=1,
                ecobalyse_id="direct-id",
                ecobalyse_name="Direct",
            )
        ]
        return _off_response(_impact(), off_ingredients)

    monkeypatch.setattr(fr_impact_score.off, "get_environmental_impact", fake_call)
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        response = await fr_impact_score.compute_fr_impact_score(_request())
    assert seen["text"] == "Egg 120.0 g"
    assert seen["lang"] == "en"
    assert seen["country"] == "FR"
    assert seen["quantity"] == "120 g"
    assert response.ecs_per_product == 2464.03
    assert response.ingredients[0].id == "i1"
    # No debug asked: debug stays empty and the raw-OFF call is not used.
    assert response.debug is None


@pytest.mark.asyncio
async def test_compute_debug_fills_off_text_and_raw_response(monkeypatch):
    """With ``debug``, the response carries the OFF text and OFF's raw JSON."""
    off_ingredients = [
        types.OFFEnvironmentalImpactIngredient(
            id="en:egg",
            text="egg",
            is_in_taxonomy=1,
            ecobalyse_id="direct-id",
            ecobalyse_name="Direct",
        )
    ]
    off_response = _off_response(_impact(), off_ingredients)
    raw = {"product": {"environmental_impact": {}}}
    seen = {}

    async def fake_call_raw(text, lang, country, quantity):
        seen["text"] = text
        return off_response, raw

    async def fake_call(*args, **kwargs):
        raise AssertionError("the debug path must use get_environmental_impact_raw")

    monkeypatch.setattr(fr_impact_score.off, "get_environmental_impact_raw", fake_call_raw)
    monkeypatch.setattr(fr_impact_score.off, "get_environmental_impact", fake_call)
    with patch_ingredients_taxonomy(_ingredients_taxonomy()):
        response = await fr_impact_score.compute_fr_impact_score(_request(debug=True))
    assert response.debug is not None
    assert response.debug.off_text == seen["text"] == "Egg 120.0 g"
    assert response.debug.off_response == raw
