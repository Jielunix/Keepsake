# Keepsake release log

## 0.4.0 · Model selection and appearance

- Choose the host agent or a separate Chat Completions model for recognition, goal changes and historical review. Both agents share the choice. Host mode remains the default.
- Added an explicit destination check before sending evidence to another server. Failed reviews retain their checkpoint. Credentials stay out of gallery settings.
- Added persistent System, Light and Dark appearance options, including live previews and system changes.
- Centralized gallery colors, type and badge sizing. Shared images retain their paper background.
- Added [model setup and upgrade instructions](README.md) and [three design proposals](DESIGN.md). The gallery redesign is awaiting review.
- Requires updated plugin copies for the new discovery tool. The local database upgrades automatically. No new runtime dependencies.

## 0.3.0 · Retrospectives and journeys

- Added source-specific permission for bounded reviews of local Codex and Hermes history and curated memory.
- Added original accomplishment dates, editable dates and resumable review checkpoints.
- Added visible and hidden future achievements that can change or be set aside quietly.

## 0.2.0 · Recognition and progression

- Added duplicate matching, editable merges and linked milestone series.
- Added focus-aware hints, a discovery cooldown and persistent reveals.
- Kept unopened achievements out of the visible collection and share previews.

## 0.1.0 · First prototype

- Introduced local SQLite storage, opt-in Codex and Hermes integrations, delayed badges, a searchable collection, monthly and yearly replays, and PNG sharing.
