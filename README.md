# MenuMarkup

**An open, plain-text format for restaurant menus.**

A MenuMarkup file reads like a printed menu in any text editor, and parses into structured data — names, prices, sizes, dietary tags, add-ons and options — without ambiguity.

```
@menumarkup: 0.1
@name: Luigi's Trattoria
@hours: Daily 11:00-22:00
@currency: USD

# Lunch
@hours: Mon-Fri 11:00-15:00

## Pizza
Wood-fired. Gluten-free crust available.
@sizes: 10" | 14"

- Margherita ... 14 | 19 [v]
  San Marzano tomato, fior di latte, basil.
  + Extra cheese ... 2 | 3
```

> **Status:** v0.1 working draft. The syntax may change before 1.0. Feedback welcome — open an issue.

## Contents

| Path | What it is |
|---|---|
| [`spec/spec.md`](spec/spec.md) | The MenuMarkup specification |
| [`examples/`](examples/) | Complete example menus |
| [`parser/python/`](parser/python/) | Reference parser (Python 3.8+, no dependencies) |
| [`tests/conformance/`](tests/conformance/) | Conformance suite: `.menu` input + expected `.json` output |

## Cheat sheet

| Line starts with | Means |
|---|---|
| `@key: value` | Metadata (restaurant, or the current menu/section). `@menumarkup`, `@name` and `@hours` are required |
| `#` / `##` / `###` | Menu / section / subsection |
| `- Name ... price [tags]` | Item (`–`/`—` and `…` also accepted; `-` and `...` preferred) |
| *indented* text | Item description |
| *indented* `+ Name ... price` | Paid add-on |
| *indented* `* Name ... +price` | Choose-one option |
| `> text` | Note shown to readers |
| `// text` | Comment for editors, never shown |

Prices: `14` · `9.50` · `MP` · `12-16` · `42+` · `+2` · `14 | 19` (one per `@sizes` column)
Hours: `Daily 08:00-16:00` · `Mon-Fri 11:00-15:00; Sat,Sun 09:00-14:00` · `Mon closed` · `varies`
Standard tags: `v` `vg` `gf` `df` `nuts` `shellfish` `raw` `spicy:1-3` `new` `popular` `seasonal`

## Try it

```sh
python3 parser/python/menumarkup.py examples/luigis-trattoria.menu
```

prints the menu as JSON.

## Writing a parser

Any language is welcome. A parser conforms to MenuMarkup 0.1 when it passes every case in `tests/conformance/`:

```sh
python3 tests/run_tests.py                          # reference parser
python3 tests/run_tests.py --cmd "node my-parser.js"  # yours
```

Your command receives a `.menu` path, must print JSON matching the `.json` file next to it, and must exit non-zero for inputs whose expected output is `{"error": true}`.

## Contributing

- **Spec changes:** open an issue first describing the real menu that the current syntax can't express. Changes land in the spec, a conformance test and the reference parser together.
- **Bugs in the parser:** add a failing conformance case with your fix.
- **Open questions** for v0.2 are listed in [spec §12](spec/spec.md#12-open-questions-for-v02).

## License

- Specification and examples: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Code (parser, test runner): [MIT](LICENSE)

See [LICENSING.md](LICENSING.md), including the policy on using the MenuMarkup name.

MenuMarkup is developed alongside PlainTextMenus, a crowd-sourced site of restaurant menus in plain text.
