# Tutorial: add the green-score to your recipe app

This tutorial shows how to feed *data you already have*
— ingredients, quantities, and optionally labels and origins —
into Score My Recipe,
and get back a green-score you can display next to each recipe.

The running example is an app that already stores recipes as structured data
(a list of ingredients with a quantity each):
a recipe app, a meal planner, a nutrition tracker, or a supermarket catalogue
usually models ingredients long before it needs an environmental score.

This tutorial will guide you in *what to send* so that a recipe stored in your database can be scored.

Every endpoint links to its reference page in the deployed API docs
(`https://api.recipes.openfoodfacts.net/docs`),
so you can dive into the exact fields, errors and examples when you need them.
This page only explains *how the pieces fit together*.

---

## The shape of the problem

The green-score is computed against Open Food Facts taxonomies,
not against free text.
So integrating it is mostly a **data translation** job:

1. Your stored ingredients become **codified ingredients** (taxonomy ids).
2. Your stored quantities become **grams**.
3. Your stored labels, origins, season flags become **taxonomy values**.
4. You send all of that to `/v1/green-score` and read the result.

The API is **stateless**: nothing you send is stored.
You keep the source of truth in your database;
you send it to the scoring endpoint whenever you need a score.

Nothing forces you to add a new UI.
The calls below can run in a background job,
when a recipe is saved, or when a recipe page is rendered.
What follows is about the **data**, not about the screens.

---

## Prerequisites

- The API is reachable at `https://api.recipes.openfoodfacts.net`.
- `POST` endpoints take a JSON body; the `GET` vocabulary endpoints take query parameters.
- **JSON fields are `camelCase` everywhere**:
  the same naming is used by the parsing endpoints (`/v1/parse_text`, `/v1/parse_csv`),
  the vocabulary endpoints and `/v1/green-score`
  (eg. `codifiedIngredient`, `quantityG`, `hasEfScore`, `missingIngredientIds`).
  For backward compatibility, JSON bodies also still accept the legacy `snake_case`
  spelling on input (`codified_ingredient`, `quantity_g`), but the responses always use `camelCase`.
- **Query parameters keep `snake_case`** (`include_synonyms`, `ingredient_id`, `taxonomy_id`),
  as is conventional for URL parameters.
- Passing `lang` (2- or 5-letter code) localizes labels and messages.
- Errors use standard HTTP status codes; validation errors are `422` with a `detail` field.

A single HTTP client wrapper is enough;
you will reuse it for every call.

---

## Step 1 — Turn your stored ingredients into codified ingredients

Your database has ingredients as rows. Something like:

| ingredient | quantity |
| --- | --- |
| wheat flour | 200 g |
| eggs | 2 |
| apple | 1 |

To score them, the API needs each one matched to an Open Food Facts ingredient id.
The easiest way to get that is to **send the data you already have as a table**,
and let the API do the matching.

### The `parse_csv` endpoint, for structured data

`POST /v1/parse_csv`
([reference](https://api.recipes.openfoodfacts.net/docs#/parse/parse_csv_v1_parse_csv_post))
takes a table and returns one structured ingredient per row.
Although its name says "CSV", it accepts **any tabular text**:
a real CSV export, a TSV dump, or a table you render from your own rows.
You build the text from your data; the user never sees it.

```json
{
  "lang": "en",
  "text": "Ingredient\tQty\tUnit\tOrigin\tLabels\nwheat flour\t200\tg\tFrance\torganic\neggs\t2\t\tFrance\teu-organic, fair-trade\napple\t1\titem\t\t"
}
```

The response contains the same ingredient shape for every row, plus a `detection` report:

```json
{
  "ingredients": [
    {
      "name": "wheat flour",
      "codifiedIngredient": { "id": "en:wheat-flour", "label": "wheat flour", "isInTaxonomy": true },
      "quantityG": 200,
      "quantityValue": 200,
      "quantityUnit": { "id": "xx:g", "label": "gram", "isInTaxonomy": true },
      "origins": { "id": "en:france", "label": "France", "isInTaxonomy": true },
      "labels": [{ "id": "en:organic", "label": "Organic", "isInTaxonomy": true }],
      "isInSeason": null,
      "isFreshPlant": null,
      "notes": []
    },
    {
      "name": "eggs",
      "codifiedIngredient": { "id": "en:egg", "label": "egg", "isInTaxonomy": true },
      "quantityG": 120,
      "quantityValue": 2,
      "quantityUnit": { "id": "item", "label": "egg", "isInTaxonomy": true },
      "origins": { "id": "en:france", "label": "France", "isInTaxonomy": true },
      "labels": [
        { "id": "en:eu-organic", "label": "EU Organic", "isInTaxonomy": true },
        { "id": "en:fair-trade", "label": "Fair trade", "isInTaxonomy": true }
      ],
      "isInSeason": null,
      "isFreshPlant": null,
      "notes": []
    },
    {
      "name": "apple",
      "codifiedIngredient": { "id": "en:apple", "label": "apple", "isInTaxonomy": true },
      "quantityG": null,
      "quantityValue": null,
      "quantityUnit": { "id": "item", "label": "apple", "isInTaxonomy": true },
      "origins": null,
      "labels": [],
      "isInSeason": false,
      "isFreshPlant": true,
      "notes": []
    }
  ],
  "detection": {
    "separator": "\t",
    "hasHeader": true,
    "rowCount": 3,
    "sampleSize": 3,
    "columns": [
      { "index": 0, "header": "Ingredient", "role": "ingredient", "confidence": 1 },
      { "index": 1, "header": "Qty", "role": "quantity", "confidence": 1 },
      { "index": 2, "header": "Unit", "role": "unit", "confidence": 0.5 },
      { "index": 3, "header": "Origin", "role": "origin", "confidence": 1 },
      { "index": 4, "header": "Labels", "role": "labels", "confidence": 1 }
    ],
    "warnings": []
  }
}
```

What matters when driving it from your data:

- **Columns are role-based, not fixed.**
  The server detects which column holds the ingredient, the quantity, the unit, the origin and the labels.
  A header row is optional: without one, the roles are inferred from the values.
  Keep your column order stable and recognizable
  (ideally with a header line) so the detection stays accurate.
- **One ingredient per row, in order.**
  Results are aligned with the input rows, so you can join them back to your database rows by position.
  Do not send rows you consider empty.

  Beware though to check "warnings" for possible skipped line (eg. line with no quantities)
  before joining.
  Eg.
  ```
      "warnings": [
      {
        "id": "csv.warnings.rows_without_number",
        "icu_template": "Rows without a numeric quantity were skipped: {rows}.",
        "params": {
          "rows": "4"
        },
        "message": "Rows without a numeric quantity were skipped: 4."
      }
    ]
  ```

- **Quantities can be split (`Qty` + `Unit`) or combined (`"200 g"`).**
  Both are understood. A bare number (`"2"`) with no unit is treated as a countable quantity.
  To make a count unambiguous, put `item` in the unit column.

  Note that the former can lead to error, if you only have numbers without units,
  the parser will consider that this column contains the weight in `g`.

- **Origins and labels are read from their columns.**
  That is the main reason to prefer `parse_csv` over `parse_text` here:
  it carries your already-known origin and label data straight into the response.
  A label cell may hold several values separated by `,`, `;` or `|`.
  Free-text labels and origins are also accepted and returned as custom entries
  (`id: null`, `isInTaxonomy: false`).
- **`quantityG` is what the score uses.**
  `quantityValue` and `quantityUnit` keep your original quantity for display;
  `quantityG` is the normalized weight the scoring endpoint needs.

> **Alternative: `parse_text`.**
> `POST /v1/parse_text`
> ([reference](https://api.recipes.openfoodfacts.net/docs#/parse/parse_text_v1_parse_text_post))
> does the same matching for **free text**, one ingredient per line
> (`"200 g flour"`, `"2 eggs"`).
> It is useful when you only have a description string,
> but interpretation might be more fragile.

**Important:** the API will try to match the ingredients name you provide to ingredients in Open Food Facts taxonomy.
For this too happen the name should be as simple as possible.
The "super juicy red onion we bought from x" would be confusing, really keep the ingredient name.


### What to keep from the response

For each ingredient, keep:

| Field | Why you keep it |
| --- | --- |
| `name` | Your own wording, echoed back by the scoring endpoint for display. |
| `codifiedIngredient` | The taxonomy match; the only field used to find an environmental footprint. `null` when nothing matched. |
| `quantityG` | The weight in grams used for scoring. |

`notes` on an ingredient explain a non-obvious parse decision,
already translated for `lang` (show `Note.message` if you surface it).

Note that the parser does a `best effort`:
* It might happen that the API was not able to convert your quantities to `g`
  (lack of information on average weight of an item, or density of a volume).
  See also [*Convert quantities to grams* section](#convert-quantities-to-grams)
* The average weight used to compute single items weight might also not be adapted to your context
* Even if an ingredient as a taxonomy match in `codifiedIngredient`, it might not be scorable.
  See [*Fix ingredient that cannot be scored* section ](#fix-ingredients-that-cannot-be-scored)

It's your responsibility to check you have valid information
and to eventually ask the user to validate or fill the gaps.


---

## Step 2 — Let your stored ids win when you already have them

Matching free text to taxonomy ids is a best guess.
If your database already stores a **normalized ingredient reference**
(EAN-based mapping, an internal ingredient catalogue, a previous match the user validated),
do not throw it away in favour of the parser's guess.

Use `/v1/ingredients`
([reference](https://api.recipes.openfoodfacts.net/docs#/suggest/get_ingredients_v1_ingredients_get))
to resolve a name or synonym to a canonical id,
or to verify an id you already trust:

```text
GET /v1/ingredients?lang=en&include_synonyms=true
```

```json
{
  "ingredients": [
    { "id": "en:apple", "label": "Apple", "synonyms": ["apples"], "hasEfScore": true },
    { "id": "en:water", "label": "Water", "synonyms": [], "hasEfScore": false }
  ]
}
```

- The list is small enough to fetch whole and match client-side
  (cache it: the response sends `Cache-Control: max-age=86400`).
- **`hasEfScore`** tells whether an ingredient can contribute to the score at all.
  Ingredients like water or salt have no Agribalyse footprint.
  Check it on *your* stored ids before sending a recipe,
  so you know which ingredients will simply not count.

The rule of thumb:
**prefer your own validated id; fall back to `parse_csv` matching; verify both with `hasEfScore`.**

---

## Step 3 — Send origin, labels and season when you have them

The score is not built from the ingredient alone.
Origin, labels, the destination country and the season all move it.
If your data already carries these, send them;
if it does not, the API applies documented defaults
(and says so in `notes`).

Use the controlled vocabularies to map your values to taxonomy items:

| Endpoint | What it gives you |
| --- | --- |
| **`GET /v1/origins`** ([reference](https://api.recipes.openfoodfacts.net/docs#/suggest/get_origins_v1_origins_get)) | Origins, used by the EPI and distance modifiers. |
| **`GET /v1/labels`** ([reference](https://api.recipes.openfoodfacts.net/docs#/suggest/get_labels_v1_labels_get)) | The labels that actually change the score (organic, fair-trade, …). |
| **`GET /v1/countries`** ([reference](https://api.recipes.openfoodfacts.net/docs#/suggest/get_countries_v1_countries_get)) | Countries for the recipe, each with a `countryCode` (ISO 3166-1 alpha-2). |

Each returns a small, cacheable list.
Store the picked value as a taxonomy item
`{ "id", "label", "isInTaxonomy": true }` next to your ingredient,
and the recipe's country as its two-letter code.

A **label bonus** applies only when the label is in the relevant list
and is compatible with the ingredient.
Two labels on the same ingredient are not stacked past the documented rules;
`notes` will tell you when a label was ignored and why.

---

## Step 6 — Compute the score

At this point each ingredient of the recipe has:

`id` (yours), `name`, `codifiedIngredient` (id + label), `weight` (grams),
`labels`, `origin`, `isFreshPlant`, `isInSeason`.

Send them to **`POST /v1/green-score`**
([reference](https://api.recipes.openfoodfacts.net/docs#/compute/green_score_v1_green_score_post)):

```json
{
  "lang": "en",
  "country": "FR",
  "accountedWeights": "scorable",
  "ingredients": [
    {
      "id": "i1",
      "name": "wheat flour",
      "weight": 200,
      "codifiedIngredient": { "id": "en:wheat-flour", "label": "Wheat flour", "isInTaxonomy": true },
      "labels": [],
      "origin": { "id": "en:france", "label": "France", "isInTaxonomy": true },
      "isFreshPlant": false,
      "isInSeason": false
    },
    {
      "id": "i2",
      "name": "eggs",
      "weight": 100,
      "codifiedIngredient": { "id": "en:egg", "label": "Egg", "isInTaxonomy": true },
      "labels": [{ "id": "en:eu-organic", "label": "EU Organic", "isInTaxonomy": true }],
      "origin": { "id": "en:france", "label": "France", "isInTaxonomy": true },
      "isFreshPlant": false,
      "isInSeason": false
    },
    {
      "id": "i3",
      "name": "mediterranean salt",
      "weight": 1,
      "codifiedIngredient": null,
      "labels": [],
      "origin": null,
      "isFreshPlant": false,
      "isInSeason": false
    }
  ]
}
```

Request notes:

- **`id` must be unique within the recipe.**
  Use your own row ids: they are echoed back, so results join cleanly to your database.
- **`weight` is in grams** — the `quantityG` from step 1.

- **`codifiedIngredient` is important but not enforced.**
  An ingredient without one is simply not scored (and shown in `missingIngredientIds`).
  This lets you score a recipe even when one ingredient could not be matched.
- **`accountedWeights`** picks the denominator of the weighted sum:
  - `"scorable"` (default) — weights each ingredient against the total of ingredients *that have a score*.
  - `"total"` — weights each ingredient against the *whole* recipe weight, unscored ingredients included.
  Choose based on whether an unmatched ingredient should lower the confidence of the score.
- **`country`** is optional; without it, the distance modifier assumes "world".

The response:

```json
{
  "globalEfScore": 0.42,
  "labelsBonus": 5.0,
  "epiModifier": 1.2,
  "distancesModifier": -0.5,
  "seasonalityModifier": 0.0,
  "numericScore": 72.4,
  "letterGrade": "B",
  "missingIngredientIds": ["i3"],
  "notes": [ { "id": "notes.distance.no_origin", "message": "Distance modifier: no origin provided, defaulting to world" } ],
  "ingredientsNotes": { "i3": [ ... ] },
  "ingredients": [
    {
      "id": "i1",
      "name": "wheat flour",
      "codifiedIngredient": { "id": "en:wheat-flour", "label": "Wheat flour", "isInTaxonomy": true },
      "matchedCode": "10602",
      "codeSource": "agribalyse_food_code",
      "agribalyse": { "code": "10602", "ciqual_code": "9410", "name_fr": "Wheat flour", "score": 0.5 }
    }
    ...
  ]
}
```

How to read it:

- **`letterGrade` / `numericScore`** — the value to display.
- **`missingIngredientIds`** — the ingredients that were not scored.
  Use it to show a "based on N of M ingredients" hint.
  It's ok if the ingredients compose a minor part of the product in mass.
- **`ingredients`** — one entry per input, joined by `id`, with `matchedCode` and the full `agribalyse` row.
  This lets you explain *why* an ingredient scored the way it did, instead of showing a black box.
- **`notes` / `ingredientsNotes`** — translated explanations of fallbacks
  (no origin, missing EPI score, ignored label…).
  `message` is ready to display; `id` and `params` are there if you want your own wording.
- **All scores are `null`** when no ingredient has an EF score.
  Then `numericScore` and `letterGrade` are `null` too:
  treat this as "not enough data", not as zero.

---


## Step 7 — Keep scores in sync with your data

Because the call is pure (same input, same output),
you can compute scores whenever your data changes:

- **Recompute when a recipe's ingredients change**: weights, matches, labels, origin, country.
- **Store the score next to the recipe** and recompute lazily.
  It is a derived value, never an input.
- **Recompute seasonality over time.**
  `isInSeason` depends on the date, so a score stored in June may change in December.
  Recompute at display time, or store the date you used.
- **Fetch the vocabularies once.**
  `/v1/ingredients`, `/v1/origins`, `/v1/labels`, `/v1/countries`, `/v1/units`
  all send `Cache-Control: max-age=86400`.

At any point, `missingIngredientIds` and the ingredient `notes`
tell you what is still missing to make a recipe's score better,
so the API itself guides the next improvement.

Please keep a reasonable timeout between changes (2-4s) to avoid flooding the server.

---

## Other useful APIs

### Convert quantities to grams

The scoring endpoint only understands **grams**.
`parse_csv` already returns `quantityG`,
but your database is not limited to what it sent:
you may have volumes (ml, cups), counts (pieces) or household units.

If you already have the quantity in `g` you should use it.

If you don't the `parse_csv` call might have done the conversion for you.


The server also provides a
**`GET /v1/convert-quantity`**
([reference](https://api.recipes.openfoodfacts.net/docs#/compute/convert_quantity_v1_convert_quantity_get))
to normalize any `(value, unit)` pair to grams:

```text
GET /v1/convert-quantity?value=1&unit=en:cup&ingredient_id=en:milk
```

```json
{ "quantityG": 240.0 }
```

- **Mass units** (`g`, `kg`, …) convert without an `ingredient_id`.
- **Volume units** (`ml`, `cup`, …) need `ingredient_id`, to look up the ingredient's density.
- **Counts** use the unit `item` and need `ingredient_id`, to look up the average weight per unit
  (`value=3&unit=item&ingredient_id=en:egg`).
- The units available for a given ingredient are listed by **`GET /v1/units`**
  ([reference](https://api.recipes.openfoodfacts.net/docs#/suggest/get_units_v1_units_get)),
  optionally narrowed with `ingredient_id`.

`convert-quantity` returns `422` when a conversion is impossible
(unknown unit, or the ingredient has no density / average weight).
In that case, decide how your app treats the ingredient:
ask for a gram value, estimate it, or mark the ingredient as not scorable.
The rest of the recipe can still be scored.

---

### Fix ingredients that cannot be scored

After matching, some ingredients have no Agribalyse match
(too generic or simply absent).
`hasEfScore: false` tells you *whether* an id is scorable.

**`GET /v1/suggest-scored-ingredient`**
([reference](https://api.recipes.openfoodfacts.net/docs#/suggest/suggest_scored_ingredient_v1_suggest_scored_ingredient_get))
tells you which *nearby ingredient* might be scorable:

```text
GET /v1/suggest-scored-ingredient?lang=en&taxonomy_id=en:vegetable
```

```json
{
  "ingredients": [
    { "id": "en:tomato", "label": "Tomato", "agribalyseCode": "20000" },
    { "id": "en:carrot", "label": "Carrot", "agribalyseCode": "20012" }
  ]
}
```

Given a broad taxonomy id, it returns the descendants that may resolve to an Agribalyse row.
Use it to move a `"vegetable"` ingredient to a concrete one,
or to build a mapping from your generic categories to scorable ingredients.
Cache it like the other vocabularies.


---

## Quick reference

All references point to `https://api.recipes.openfoodfacts.net/docs`.

| Endpoint | Method | Purpose |
| --- | --- | --- |
| [`/v1/parse_csv`](https://api.recipes.openfoodfacts.net/docs#/parse/parse_csv_v1_parse_csv_post) | POST | Table of ingredients (with optional origin/labels) → codified ingredients |
| [`/v1/parse_text`](https://api.recipes.openfoodfacts.net/docs#/parse/parse_text_v1_parse_text_post) | POST | Free-text ingredients → codified ingredients |
| [`/v1/ingredients`](https://api.recipes.openfoodfacts.net/docs#/suggest/get_ingredients_v1_ingredients_get) | GET | Ingredient lookup, with `hasEfScore` |
| [`/v1/suggest-scored-ingredient`](https://api.recipes.openfoodfacts.net/docs#/suggest/suggest_scored_ingredient_v1_suggest_scored_ingredient_get) | GET | Scorable alternatives for an unscorable ingredient |
| [`/v1/origins`](https://api.recipes.openfoodfacts.net/docs#/suggest/get_origins_v1_origins_get) | GET | Origin vocabulary |
| [`/v1/labels`](https://api.recipes.openfoodfacts.net/docs#/suggest/get_labels_v1_labels_get) | GET | Green-score-relevant labels |
| [`/v1/countries`](https://api.recipes.openfoodfacts.net/docs#/suggest/get_countries_v1_countries_get) | GET | Recipe countries, with `countryCode` |
| [`/v1/units`](https://api.recipes.openfoodfacts.net/docs#/suggest/get_units_v1_units_get) | GET | Units, optionally narrowed by ingredient |
| [`/v1/convert-quantity`](https://api.recipes.openfoodfacts.net/docs#/compute/convert_quantity_v1_convert_quantity_get) | GET | `(value, unit[, ingredient])` → grams |
| [`/v1/green-score`](https://api.recipes.openfoodfacts.net/docs#/compute/green_score_v1_green_score_post) | POST | Ingredients → green-score and its breakdown |
