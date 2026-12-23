# Keepsake gallery design

Each interface theme presents the same collection, Field Journal and Star Atlas. A story’s theme, such as Adventure, always describes the achievement. The interface theme controls how the gallery displays it.

## Collection layouts

**Classic** keeps the Cabinet as the default. The two other layouts open the journal directly from a row or print.

**Library** follows the compact list in [Steam Achievements](https://steamcommunity.com/achievements/620). Each row shows a square crop of the original illustration, title, description and earned date. The date comes from the accomplishment, even when discovery was delayed. The count includes only the revealed stories matching the current filters. Keepsake has no global rarity data or fixed set of achievements to complete.

![Library in dark mode](../../screenshots/library.png)

**Scrapbook** emphasizes the recollection. A paper frame, a strip of tape and a dated note sit together on each card. On phones, the cards form a single column.

![Scrapbook in light mode](../../screenshots/scrapbook.png)

### Cabinet

The [medal tray](../../screenshots/preview.png) keeps the selected story visible beside the collection. A brass outline marks the selection. The star in each corner toggles a favorite independently. On a phone the display sits above the tray and a tap opens the journal directly, so reading a medal never requires scrolling back to the display.

A face-down medal shows only the number of available surprises. **Reveal** acknowledges one and opens its journal page. Search, filters, series, replays and exports all use the revealed collection. Hidden goals leave no spaces in the tray or the sky.

## Field Journal

![A dated print and the story of Above the Clouds](../../screenshots/journal.png)

The print uses the same drawing as the medal, with a rectangular crop. Its caption gives the accomplishment date. The facing page shows the source, title, recollection and theme. The pages stack on narrow screens. Ordinary paging follows the collection selection. Reveal next advances through due, unseen stories independently of filters, then offers Done.

## Star Atlas

![A dark yearly replay with six connected stars and the first story selected](../../screenshots/atlas.png)

Each star represents one opened achievement. The dashed path follows the year from earliest to latest, six entries at a time. The dated list includes every entry and the year summary. This gives readers a way to navigate without relying on position or abbreviated labels. A one-story year has a single star. The recap uses the whole year before the user adjusts the export selection.

## Theme format

The [bundled files](../themes) are plain JSON. To try a palette in a development checkout, copy [classic.json](../themes/classic.json) to `keepsake/themes/sunrise.json`, change `name` to `Sunrise`, and adjust a color pair such as `"accent": ["#903c2d", "#ffb894"]`. Restart the gallery. The file appears in **Settings → Interface theme** without changes to application code. Keep all required fields and test both modes.

| Field | Version 1 |
| --- | --- |
| File name | Stable ID of 1–40 lowercase letters, digits or hyphens beginning with a letter, followed by `.json` |
| `version` | Integer `1` |
| `name` | Printable display label of 1–40 characters |
| `layout` | `cabinet`, `list` or `album` |
| `font` | `serif` or `sans` for display type |
| `colors` | All 17 named colors in the example, each a pair of six-digit hex strings ordered light then dark |

[themes.py](../themes.py) validates the bundled files. Unsupported keys, layouts, fonts and malformed colors fail validation. The loader skips invalid files with a terminal warning. Classic is required. Labels are inserted as plain text. The format has no fields for scripts, markup, CSS rules, file paths or remote assets. A missing saved ID falls back to Classic. The collection stores the ID and appearance separately. A future importer could validate the same portable file without including any stories or settings.

[presentation.js](../presentation.js) selects the card template and sets CSS properties. [gallery.css](../gallery.css) supplies shared controls and [layouts.css](../layouts.css) supplies layout styles. The application owns interaction, accessibility, reveal rules and sharing in [gallery.js](../gallery.js). New layouts require application code. New palettes can reuse existing layouts.

[art.js](../art.js) draws the same motif locally as a medal, square or print. The gallery loads no external fonts, illustrations or scripts. The sky stays dark for contrast. PNG exports use a fixed paper palette. Reduced motion skips the reveal animation.

## Checking the gallery

Run `python3 keepsake demo` with a fresh temporary collection.

1. Check that the Cabinet shows 10 medals and two ready. Open the latest year and its share preview. *Side B, At Last* and *Above the Clouds* should be absent from both.
2. Reveal *Side B, At Last*. Press the right arrow in the open journal. Check that *Above the Clouds* opens with its series, **All caught up** and **Done**. Reload and check that all 12 medals remain. Filter to Adventure and page through its three stories with the arrow keys.
3. In the latest year, move from the sixth story to the seventh. Jump to the last story, finish the year and replay it. Check that **Share recap** offers all 11 stories in that year. Open the prior year to check the single star.
4. Play a month and a series. Save a PNG with one story deselected and check the preview against the saved file.
5. With a search active, preview Library, then close Settings without saving. Confirm Classic and the same results return. Save Library in Dark mode, reload, and check that selecting a row opens the journal.
6. Repeat in Scrapbook with Light and System modes. Verify favorites, the hidden journey, yearly stars and PNG selection. Check both wide and phone layouts, keyboard focus, Escape and reduced motion.
