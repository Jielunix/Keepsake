# Keepsake — Requirements and Code Review

## 1. Product vision

Keepsake is a lightweight plugin for AI agents that discovers meaningful achievements from users' everyday lives, surprises them with personalised unlocks, and preserves their experiences in a collectible achievement library.

**Live your life. Let achievements find you.**

## 2. Achievement discovery

- Automatically discover meaningful accomplishments from conversations, projects, agent memory and other authorised context.
- Generate personalised achievement names, descriptions and visual representations.
- Recognise personal growth, learning, creativity, relationships, resilience and life milestones, rather than exclusively rewarding productivity.
- Avoid fabricated, trivial, repetitive or unjustified achievements.
- Prefer small, specific milestones grounded in evidence. Running a first Java program can earn “Hello, World!” without implying mastery.

## 3. Discovery modes

**Initial discovery**
- Upon installation and user authorisation, perform a one-time retrospective scan of existing conversation history and agent memory.
- Populate the initial achievement collection.
- Preserve original accomplishment dates where known.
- Record scan completion to prevent unnecessary repeated historical scans.

**Incremental discovery**
- Run initial and incremental reviews independently of new chat prompts while the plugin runs.
- Analyse only new or changed authorised evidence. Share completed reviews with live discovery where the evidence can be identified.

**Live discovery**
- Discover achievements naturally during normal agent usage.
- Process new or changed information incrementally.
- Avoid interrupting normal agent tasks.

**Manual discovery**
- Allow an explicit full rescan of all authorised history and memory, ignoring prior progress. Preserve existing achievements and edits.
- Live-discovery hooks must not prevent authorised manual scans.
- Do not automatically repeat full historical scans daily.

## 4. Achievement states and lifecycle

Support:

- Unlocked achievements.
- Locked achievements derived from users' goals and ongoing journeys.
- Hidden achievements that preserve a sense of surprise.
- Standalone achievements.
- Progressive achievement series, such as Junior, Senior and Master.

Compare new achievement candidates against the existing collection. Detect semantic duplicates, merge overlapping achievements and recognise meaningful progression.

Allow users to edit, merge and remove achievements. Keep unfinished goals, including hidden ones, indefinitely until the user explicitly removes them. Only confirmed completion unlocks a goal. Never retire one automatically.

## 5. Notifications

- Notify users when new achievements are unlocked.
- Preserve an element of surprise through appropriately timed or delayed notifications.
- Avoid excessive notifications and interruptions.
- Allow users to reveal and revisit newly discovered achievements.

## 6. Collection and replay

- Provide a browsable achievement collection containing artwork, descriptions, dates and achievement states.
- Present achievement series and ongoing journeys clearly.
- Allow users to share individual achievements.
- Allow users to generate shareable achievement replays on demand.
- Automatically generate monthly and yearly replays and notify users when available.
- Let users control what information is included in shared content.

## 7. Agent compatibility

- Support Codex and Hermes Agent, with room for integration with other AI agents.
- Reuse existing agent capabilities, authentication and infrastructure wherever possible.
- Avoid unnecessary coupling to a single agent or model provider.
- Support installation, configuration and normal operation across local Codex profiles.

## 8. Model configuration and performance

- Use the host model for live discovery and an independently configurable lightweight model for all scans.
- Support lightweight models such as GPT-6.2 Sol where available.
- Verify that the configured model is actually used.
- Avoid silently falling back to more expensive models.
- Minimise model calls, token consumption, CPU usage and background processing.
- Avoid repeatedly processing previously analysed context.
- Keep normal agent performance unaffected as far as reasonably possible.

## 9. User interface and themes

- Provide a sophisticated, game-inspired achievement collection.
- Offer a warmer visual alternative for non-gamers.
- Support light, dark and system-default appearance.
- Clearly distinguish unlocked, locked, hidden and progressive achievements.
- Separate visual presentation from application functionality.
- Leave room for users to create, import and share custom themes in the future.

Advanced theme editors, theme marketplaces and extensive customisation are not required at this stage.

## 10. Privacy and reliability

- Analyse only information authorised by the user.
- Keep personal achievements and source information private by default.
- Never automatically publish private achievements or replays.
- Keep achievements independent of chat deletion by default. Offer removal on confirmed source deletion where supported, preserving achievements supported by other authorised evidence.
- Respect privacy erasure. Distinguish Delete from Delete and don’t suggest again.
- Handle interrupted scans and model failures without corrupting the achievement collection or creating unnecessary duplicates.

## 11. Engineering principles

- Keep Keepsake lightweight, simple to install and easy to maintain.
- Prefer existing infrastructure and agent capabilities over introducing new dependencies.
- Avoid premature optimisation and overengineering.
- Maintain clear installation, configuration and troubleshooting documentation.

---

# Code review instructions

Review the current codebase against every requirement above. Inspect the actual implementation rather than relying solely on documentation or previous agent reports.

For each requirement, classify it as:

- Implemented
- Partially implemented
- Missing
- Incorrectly implemented
- Unable to verify

Provide relevant file paths and code references as evidence.

Pay particular attention to:

- Conflicts between initial, live and manual discovery.
- Hook behaviour and restrictions.
- Duplicate achievements and progression.
- Actual model selection and token consumption.
- Repeated scans and unnecessary background processing.
- Privacy, data persistence and cross-profile compatibility.
- Installation and configuration reliability.

Run appropriate existing tests and safe integration tests where possible.

Produce:

1. A concise implementation status report.
2. A prioritised list of bugs and missing requirements.
3. Recommendations for simplification.
4. A minimal improvement plan.

**Do not modify the implementation yet. Complete the review first and wait for my approval.**