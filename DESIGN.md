# Collection design review

These proposals explore the same fictional moments. None changes the shipped collection. Each should support light and dark viewing, keyboard access, reduced motion, and the same privacy rules for reveals and exports.

## Cabinet

Treat each achievement as a small enamel object. Pick a medal from the tray to bring it into a larger display beside its date and story. A new medal arrives face down and turns over on request. The tray is easy to scan and can keep the existing search, filters and favorites. This is the recommended starting point for a growing collection.

## Field Journal

Make the story the main reward. Each entry pairs a landscape print with a personal recollection and a dated stamp. Turning a page reveals the next memory. A yearly replay reads like a book. A compact index would help people find a specific achievement in a long journal.

## Star Atlas

Place related achievements along paths in a night sky. Selecting a star reveals a memory. A new discovery lights up a connection only when opened. Hidden goals leave no empty slots. This would work particularly well for a replay. A large collection would also need a searchable list and a non-spatial reading order.

## What stays flexible

The current gallery uses CSS properties for surfaces, typography, accents, badge size and card corners. The original SVG renderer owns illustration palettes and motifs. Keep achievement data independent of surface colors and visual treatment. Selection of custom themes, downloadable styles and a theme editor are outside this release.
