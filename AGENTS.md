# AGENTS.md

## Cursor Cloud specific instructions

### Project overview

Crowdfunding scraper Discord bot (`my-bot/`). Single Python script that scrapes Makuake, READYFOR, CAMPFIRE, and Kickstarter for projects matching Japanese keywords, and notifies a Discord channel via webhook.

### Running the bot

- **Start command:** `python my-bot/main.py` — runs an infinite scheduler loop (daily at 12:00).
- **One-off scan:** invoke `check_all_sites()` directly (e.g. `python -c "import main; main.check_all_sites()"` from `my-bot/`).
- The Discord webhook URL in `main.py` is a placeholder (`あなたのURL`). Without a real webhook, Discord notifications will fail but scraping/filtering still works.

### Data file

- `my-bot/data.json` stores previously notified URLs. It must contain valid JSON (empty array `[]` for fresh state). If the file is empty (zero bytes), `check_all_sites()` will raise a `JSONDecodeError`.

### Linting

- No linter is configured in the repo. Use `flake8 my-bot/main.py` or `pylint my-bot/main.py` for ad-hoc checks.

### Testing

- No automated test suite exists. Validate by running `check_all_sites()` and checking console output.
- Some sites (Makuake, Kickstarter) return HTTP 403 from cloud IPs; this is normal and handled by the bot's try/except.

### Dependencies

- See `my-bot/requirements.txt`. Install with `pip install -r my-bot/requirements.txt`.
