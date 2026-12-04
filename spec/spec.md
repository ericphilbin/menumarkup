# MenuMarkup Specification — v0.1 (Draft)

*Status: working draft · Date: 2026-12-03 · File extension: `.menu` · Encoding: UTF-8 · License: CC BY 4.0*

MenuMarkup is an open, plain-text format for restaurant menus. A MenuMarkup file should read like a printed menu when opened in any text editor, and parse into structured data (name, price, tags, options) without ambiguity.

## 1. Design principles

1. **Readable as-is.** The source file *is* the plain-text menu. No rendering step should be needed to understand it.
2. **Line-oriented.** Every line's meaning is decided by its first characters. One line, one thing. This keeps crowd-sourced edits and diffs clean.
3. **Few rules, no surprises.** Six line types cover almost every real menu. Anything not recognized is plain description text, never an error, except where noted.
4. **Writable from a photo.** A contributor transcribing a paper menu should be able to type it without consulting the spec more than once.
5. **Open and versioned.** Every file declares its spec version. Extensions use documented, namespaced keys.

## 2. At a glance

```
@menumarkup: 0.1
@name: Luigi's Trattoria
@hours: Daily 11:00-22:00
@currency: USD

# Lunch
@hours: Mo-Fr 11:00-15:00

## Pizza
Wood-fired. Gluten-free crust available.
@sizes: 10" | 14"

- Margherita ... 14 | 19 [v]
  San Marzano tomato, fior di latte, basil.
  + Extra cheese ... 2 | 3
```

## 3. Line types

A line is classified by its leading characters (after stripping leading whitespace, except where indentation matters).

| Starts with | Line type | Example |
|---|---|---|
| `@key:` | Directive (metadata) | `@hours: Daily 17:00-22:00` |
| `#`, `##`, `###` | Heading | `## Antipasti` |
| `- ` (or `– `, `— `) | Item | `- Bruschetta ... 9.50 [v]` |
| *(indented)* `+ ` | Add-on | `  + Avocado ... 2` |
| *(indented)* `* ` | Option choice | `  * Fries` |
| *(indented)* other text | Item description, or section/menu description when no item is above it | `  Grilled bread, tomato.` |
| `> ` | Note | `> 18% gratuity for 8+.` |
| `//` | Comment (not rendered) | `// price unverified` |
| other text | Section/menu description | `Served with a side.` |
| blank | Separator | |

**Indentation** means one or more spaces or a tab. Two spaces is recommended.

**Look-alike spaces.** Non-breaking spaces (U+00A0), figure spaces (U+2007) and narrow non-breaking spaces (U+202F) are treated as ordinary spaces everywhere in a file. They are invisible, and text copied from websites often contains them, so `–` followed by a non-breaking space is still an item marker.

**Indented descriptions under headings.** An indented text line describes the nearest item above it. If there is no item above it in the current section or menu (it comes right after a heading, a directive or a note), it describes that section or menu instead, exactly like unindented description text. Both forms can be mixed:

```
## Cafe Sandwiches
  Served with chips or side green salad.

- Ham & Brie ... 16.95
  Dijon mustard, peach-pepper jam & arugula.
```

Indented `+ ` and `* ` lines still need an item above them.

## 4. Document structure

```
document
├── header directives (restaurant metadata)
├── notes
└── menu  (# heading)         e.g. Lunch, Dinner, Drinks
    ├── directives, description, notes
    └── section  (## heading)   e.g. Antipasti, Pizza
        ├── subsection (### heading) — optional
        ├── directives, description, notes
        └── items
            ├── description
            ├── add-ons
            └── option groups → choices
```

- A file with only one menu may omit the `#` heading and start directly with `##` sections. Parsers create an untitled menu.
- Items must appear under a `##` or `###` section.
- Text before the first heading must be directives, notes, comments or blank lines.

## 5. Directives

Format: `@key: value` on its own line, not indented. Keys are lowercase letters, digits and hyphens.

A directive applies to the **scope it appears in**: before any heading it describes the restaurant; after a heading it describes that menu or section, and is inherited by everything inside it.

### 5.1 Header directives (restaurant)

| Key | Required | Meaning |
|---|---|---|
| `menumarkup` | **yes** (first line) | Spec version, e.g. `0.1` |
| `name` | **yes** | Restaurant name |
| `hours` | **yes** | When the restaurant is open. Format in §5.3 |
| `address` | recommended | Street address, one line |
| `phone` | | E.164 preferred, e.g. `+1 916-555-0100` |
| `website` | | URL |
| `cuisine` | | Free text, comma-separated |
| `currency` | recommended | ISO 4217 code (`USD`, `EUR`). Default: unspecified |
| `updated` | recommended | Date menu was verified, ISO 8601 (`2026-12-01`) |
| `source` | | How it was obtained: `photo`, `website`, `in-person`, … |
| `language` | | BCP 47 tag, e.g. `en`, `es-MX` |

### 5.2 Scope directives (menu / section)

| Key | Meaning | Example |
|---|---|---|
| `hours` | When this menu/section is served, if narrower than the restaurant's hours | `@hours: Mo-Fr 11:00-15:00` |
| `sizes` | Column labels for the multi-price items that follow, separated by `\|`. Positional (see below) | `@sizes: Glass \| Bottle` |
| `price` | Default price for items in scope that list none | `@price: 4` |

**`@sizes` is positional.** Inside a section, it applies to the items written *after* it, until the next `@sizes` line or the end of the section. Put it where the sizes start on the printed menu: single-size items can come first, and one section can switch between size sets.

```
## Coffee
- Espresso ... 3.95
- Cortado ... 4.45
@sizes: 12 oz | 16 oz
- Drip Coffee ... 3.95 | 4.45
- Latte ... 5.45 | 5.95
```

A `@sizes` on a menu (after a `#` heading, before its first section) applies from the start of every section in that menu, until a section sets its own.

### 5.3 Hours format

`@hours` is required in the header and optional on menus and sections. Every `@hours` value, wherever it appears, must follow this format; a parser rejects anything else.

```
hours   = "varies" | window *( ";" window )
window  = days ( ranges | "closed" )
days    = "Daily" | day [ "-" day ] *( "," day [ "-" day ] )
day     = "Mo" | "Tu" | "We" | "Th" | "Fr" | "Sa" | "Su"
ranges  = time "-" time *( "," time "-" time )
time    = HH ":" MM         ; 24-hour, 00:00 to 24:00
```

Days are two-letter codes, `Mo Tu We Th Fr Sa Su`, the same codes OpenStreetMap uses for opening hours. Three-letter forms such as `Mon` are not accepted. Spaces around `;` and after commas are optional.

| Example | Meaning |
|---|---|
| `Daily 08:00-16:00` | Every day, 8 am to 4 pm |
| `Mo-Fr 11:00-15:00; Sa,Su 09:00-14:00` | Different weekday and weekend hours |
| `Tu-Su 11:00-14:00, 17:00-22:00; Mo closed` | Closed between lunch and dinner, and on Mondays |
| `Fr-Sa 18:00-02:00` | An end time earlier than the start time runs past midnight |
| `varies` | Hours change (food trucks, seasonal stands); say more in a note |

### 5.4 Extensions

Unknown keys must be preserved by parsers and ignored by renderers. Non-standard keys should be prefixed `x-`, e.g. `@x-instagram: luigis`.

## 6. Items

```
- Name ... price [tags]
```

- **Item marker**: a hyphen and a space (`- `) at the start of an unindented line. Parsers must also accept an en dash (`– `) or em dash (`— `) followed by a space, because word processors, phones and websites often turn typed hyphens into dashes. The hyphen is the canonical form: write it, and expect tools to suggest it.
- **Name**: everything between the item marker and the price leader.
- **Price leader**: three or more dots, or the single ellipsis character `…`, with whitespace on both sides (` ... ` or ` … `). If several appear, the **last** one separates name from price. Contributors may use more dots to align prices visually. Three dots is the canonical form.
- **Price**: optional (see §7). An item with no leader has no price, or inherits `@price`.
- **Tags**: optional, in square brackets, anywhere on the line (end is conventional). See §8.

### 6.1 Description
Indented plain-text lines under an item. Consecutive lines are joined with a single space. Blank lines between an item and its indented lines are allowed; an indented line always belongs to the nearest item above it in the same section.

### 6.2 Add-ons
Indented `+ ` lines: optional extras that add cost.
```
- Calamari Fritti ... 14
  + Spicy marinara ... 1.50
```
Add-on prices are amounts added to the item price.

### 6.3 Option groups
Indented `* ` lines form a "choose one" group. If the indented line immediately before the group ends with `:`, it becomes the group's label. A description line or another label ends the group.
```
- Chicken Pesto ... 15
  Choose a side:
  * House salad
  * Fries
  * Minestrone ... +2
```
Choices without a price are included. A price on a choice is a difference from the base (`+2`, or `-1`). Required counts can be stated in the label (`Choose 2 toppings:`); structured counts are deferred to a future version.

## 7. Prices

| Form | Meaning |
|---|---|
| `14`, `14.50` | Amount in the document currency |
| `$14`, `€14` | Amount with symbol (allowed; `@currency` preferred) |
| `12-16` | Range. `12–16` (en dash) and `12—16` (em dash) are also accepted; parsers normalize them to a hyphen |
| `42+` | Starting at |
| `+2` | Price difference (choices, add-ons) |
| `MP` | Market price / ask server |
| `14 \| 19` | One price per `@sizes` column, in order |

Rules:
- Decimal separator is `.`. No thousands separators.
- Multi-price items should have exactly as many columns as the `@sizes` in effect for them. A blank column is not allowed; use `-` to mark "not available in this size" *(proposed, see §12)*.

### 7.1 Displaying multiple prices

The `|` between prices is part of how the menu reads, not just syntax. A renderer showing a multi-price item must separate the prices with ` | `, and must show the `@sizes` labels the same way, with each label lined up over its price column. The labels appear where the `@sizes` line was written, immediately before the first item it applies to, and again wherever the sizes change:

```
                                                       10" | 14"
Margherita [v] .......................................  14 |  19
  + Extra cheese .....................................   2 |   3
```

Each column is as wide as its widest label or price among the items that share those sizes, with values right-aligned so decimal amounts line up.

## 8. Tags

Square brackets containing one or more tags separated by commas or spaces: `[v, gf]`, `[v][gf]`. Tags are case-insensitive.

### 8.1 Standard tags

| Tag | Meaning |
|---|---|
| `v` | Vegetarian |
| `vg` | Vegan |
| `gf` | Gluten-free |
| `df` | Dairy-free |
| `nuts` | Contains nuts |
| `shellfish` | Contains shellfish |
| `raw` | Raw/undercooked (consumer advisory applies) |
| `spicy`, `spicy:1`–`spicy:3` | Heat level |
| `new` | New item |
| `popular` | House favorite / signature |
| `seasonal` | Seasonal or limited-time |

Tags record what the menu itself says. Contributors should not add dietary tags the restaurant does not claim.

### 8.2 Custom tags
Any other lowercase word (letters, digits, hyphens, `:`) is allowed. Renderers show unknown tags as-is.

## 9. Notes and comments

- `> text` is a **note** — part of the menu, shown to readers (gratuity policy, allergen warnings, "cash only"). It attaches to the current scope: document, menu or section.
- `// text` is a **comment** — for editors only, never rendered. Use it for provenance and uncertainty: `// couldn't read this price in the photo`.

## 10. Escaping

A backslash makes the next character literal: `\[`, `\...`, `\…`, `\-` (or `\–`, `\—`) at line start, `\@`, `\#`, `\>`.

## 11. Data model

The conformance tests in `tests/conformance/` are the normative examples of this model: each `.menu` file has a `.json` file with the exact expected output, or `{"error": true}` where the input must be rejected.

A conforming parser produces this structure (shown as JSON):

```json
{
  "menumarkup": "0.1",
  "meta": { "name": "...", "hours": "Daily 11:00-22:00", "currency": "USD" },
  "notes": ["..."],
  "menus": [{
    "title": "Lunch",
    "attrs": { "hours": "Mo-Fr 11:00-15:00" },
    "sections": [{
      "title": "Pizza", "level": 2,
      "description": "...",
      "items": [{
        "name": "Margherita",
        "price": ["14", "19"],
        "sizes": ["10\"", "14\""],
        "tags": ["v"],
        "description": "...",
        "addons": [{ "name": "Extra cheese", "price": ["2", "3"] }],
        "options": [{ "label": "Choose a side", "choices": [{ "name": "Fries" }] }]
      }]
    }]
  }]
}
```

Prices are kept as strings so `MP`, `42+` and `12-16` survive unchanged.

Inherited directives (`@price`, `@hours`) stay in the `attrs` of the scope where they were written; parsers do not copy them into each item. Consumers resolve an item's effective value by walking up: item → section → menu → document.

`@sizes` is the exception, because it is positional: a parser records the size labels in effect on **each item** as `"sizes"`. Items before any `@sizes` have no `"sizes"` key. A menu-level `@sizes` also stays in that menu's `attrs`.

### 11.1 Errors
A parser **must** reject: a missing `@menumarkup` line; a missing header `@hours`; an `@hours` value that doesn't follow §5.3; an item outside a section; an indented `+ ` or `* ` line with no item above it; a malformed price after a leader; description text, indented or not, before the first heading. Everything else is tolerated.

## 12. Open questions for v0.2

1. **Unavailable size marker**: `-` vs. `n/a` inside a multi-price row.
2. **Combos and set menus**: prix-fixe courses ("choose one from each"), bundles.
3. **Structured option rules**: min/max picks, required vs. optional.
4. **Multilingual menus**: parallel names (`Name / Nombre`) or separate files per language.
5. **Price history**: should `updated` live per item for crowd-sourced freshness?
6. **Identity**: a stable restaurant ID (e.g. OpenStreetMap node) for deduplication across contributors.
7. **File extension**: `.menu` vs. `.mmu`. Checking for conflicts with existing registrations.
8. **Canonical formatter**: a full standard pretty-print (column width, dot-leader alignment) so every menu looks consistent. §7.1 covers multi-price display; the rest is open.

## 13. License

This specification is licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Reference implementations are released under the MIT License. Menu data published on PlainTextMenus is available under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See `LICENSING.md` for details, including use of the MenuMarkup name.

## 14. Version history

| Version | Date | Notes |
|---|---|---|
| 0.1 | 2026-12-03 | First draft. Revised the same day: header `@hours` required with a defined format (§5.3); multi-prices displayed with `\|` (§7.1); en/em dash item markers and `…` price leaders accepted (§6); `@sizes` made positional (§5.2); indented description lines allowed under headings (§3); dashes accepted in price ranges (§7); look-alike spaces treated as spaces (§3); two-letter day codes (§5.3) |
