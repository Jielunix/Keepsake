# Keepsake gallery design

One collection supports three ways to revisit a moment. Each view uses the same title, story, accomplishment date and illustrated motif.

## Cabinet

The [medal tray](preview.png) keeps the selected story visible beside the collection. A brass outline marks the selection. The star in each corner toggles a favorite independently. On a phone the display sits above the tray and a tap opens the journal directly, so reading a medal never requires scrolling back to the display.

A face-down medal shows only the number of available surprises. **Reveal** acknowledges one and opens its journal page. Search, filters, series, replays and exports all use the revealed collection. Hidden goals leave no spaces in the tray or the sky.

## Field Journal

![A dated print and the story of Above the Clouds](journal.png)

The print uses the same drawing as the medal, with a rectangular crop. Its caption gives the accomplishment date. The facing page shows the source, title, recollection and theme. The pages stack on narrow screens. Paging follows the Cabinet selection. A reveal outside that selection opens in the full collection so the new story remains readable without clearing filters.

## Star Atlas

![A dark yearly replay with six connected stars and the first story selected](atlas.png)

Each star represents one opened achievement. The dashed path follows the year from earliest to latest, six entries at a time. The dated list includes every entry and the year summary. This gives readers a way to navigate without relying on position or abbreviated labels. A one-story year has a single star. The recap uses the whole year before the user adjusts the export selection.

## Rendering and appearance

[art.js](keepsake/art.js) draws the selected motif locally as SVG. [gallery.js](keepsake/gallery.js) builds the tray, journal and replay from the existing gallery response. [gallery.html](keepsake/gallery.html) defines the palettes and layouts. The gallery loads no external fonts, illustrations or scripts.

System, Light and [Dark](dark.png) share the same controls. The green medal display and night sky stay dark in both modes. The journal paper, replay panel and surrounding controls follow the selected appearance. PNG exports use a fixed paper palette. Reduced motion skips the reveal animation.

## Checking the gallery

Run `python3 keepsake demo` with a fresh temporary collection.

1. Check that the Cabinet shows 11 medals. Open the latest year and its share preview. *Above the Clouds* should be absent from both.
2. Reveal the new achievement. Verify the date, its series and the new count of 12. Filter to Adventure and page through its three stories with the arrow keys.
3. In the latest year, move from the sixth story to the seventh. Jump to the last story, finish the year and replay it. Check that **Share recap** offers all 11 stories in that year. Open the prior year to check the single star.
4. Play a month and a series. Save a PNG with one story deselected and check the preview against the saved file.
5. Switch appearance, close without saving, then save and reload. Check both wide and phone layouts, keyboard focus, Escape and reduced motion.
