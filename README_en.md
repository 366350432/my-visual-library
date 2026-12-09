# My Visual Library

A personal, numbered visual reference library for e-commerce design. It merges
`yang0/handraw-style` and several awesome repositories into one clean library,
then adds a two-mode workflow on top.

> Pain point → fix: vague style descriptions → 376 numbered styles; weak
> composition → 151 layout structures; brand drift → 40 brand assets and
> 582 reference images; slow templating → 21 campaign templates; hard to
> reverse-engineer a good image → Mode A; unsure what to choose → Mode B+C.

## Structure

| Layer | Library | Code | Entries | Images |
| :--- | :--- | :--- | ---: | ---: |
| Call | Layout structures | `BS` | 151 | 150 |
| Call | Style & texture | `FG` | 376 | 376 |
| Call | Brand assets | `PP` | 40 | 36 |
| Call | Campaign templates | `YM` | 21 | 20 |
| Retrieval | Fused catalogue A–I | `V` | 588 | 582 |
| Cases | awesome cases (7 + 14 categories) | `EV` / `FS` / `BL` | 1431 | 1430 |

`catalog/*.csv` is the single source of truth. `GALLERY.md`, `INDEX.md`, the
`*.md` catalogues and `references/*.json` are generated artifacts.

## Install

Send this to your AI assistant:

```text
Install this Skill: https://github.com/366350432/my-visual-library
```

Keep the repository root intact: `SKILL.md`, `images/`, `prompts/` and
`catalog/` must stay together.

## Usage

- **Mode A**: reverse-engineer a reference image across nine dimensions, with
  optional local-only passes (lighting / composition / product texture).
- **Mode B+C**: six-item intake → three differentiated plans → pick a number →
  confirm before generation → seven-section review sheet.
- **Retrieval**: call `V-185` or a category such as `E` and get bilingual prompts.
- **Cases**: ask for `EV-0001`, or "three awesome poster cases", and get the
  reference image plus its full prompt from `references/awesome_prompts.json`; open a card in `gallery/awesome.html` to read and copy it.

Open `gallery/index.html` for an offline searchable gallery, or
`gallery/upstream/index.html` for the original six-page handraw-style gallery
(styles / layouts / colors / assets / tutorials / characters). Its image paths
were rewritten to this library's numbered assets and work offline.

## Rebuild

```bash
python scripts/build_prompts.py
python scripts/build.py
python scripts/build_catalog.py
python scripts/build_awesome.py
```

## Sources

MIT + attribution: `yang0/handraw-style`. CC0: `EvoLinkAI/awesome-gpt-image-2-API-and-Prompts`.
MIT: `buluslan/gpt-image2-ecommerce`, `freestylefly/awesome-gpt-image-2`.
See `LICENSE.md`, `DEPENDENCIES.md` and `MANIFEST.md`.
