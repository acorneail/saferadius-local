# SafeRadius Local weekly digest (LOCAL ONLY: nothing is sent or deployed)

Schedule (Aaron): look up data **Sunday night**, send **Monday 7:00 AM ET**. Registry content is **OFF** (`REGISTRY_ENABLED = False`, stub only) until Offenders.io confirms Michigan redistribution permission in writing, legal review is done, and Aaron confirms in chat.

    python3 build_digest.py --preview        # fetch real items, write preview/sample-digest.html + .txt
    python3 build_digest.py --fetch-only     # fetch + save data/YYYY-MM-DD.json
    python3 build_digest.py --data data/2026-11-18.json --subscribers subs.json --out outbox/

- Sources and why: `SOURCES.md`. City of Lapeer first-seen state: `state/`.
- Each item shows the headline, the town or area, source · date, and a **"Read the full description →"** link to the original page.
- Subscribers get "Near you" (home town + daycare/school towns) first, then "Around Lapeer County". Only submissions with `consent` and `include_crime` checked get an email. News items have no coordinates, so the ½/1/2-mile radius can't apply to news; it's matched by town. The radius matters for registry only (disabled).
- `send_email()` raises NotImplementedError. **Email provider is TBD (Aaron to choose).**
- The footer uses placeholders `{{UNSUBSCRIBE_URL}}`, `{{MANAGE_URL}}` and `{{MAILING_ADDRESS}}`. CAN-SPAM requires a real postal address, so never invent one.

## Pulling subscribers (not set up)
`load_subscribers_from_netlify(site_id, token)` reads the `weekly-digest` form through the Netlify API, read-only:
1. `GET https://api.netlify.com/api/v1/sites/{site_id}/forms` → the form whose name is `weekly-digest`
2. `GET https://api.netlify.com/api/v1/forms/{form_id}/submissions?per_page=100&page=N` (header `Authorization: Bearer <token>`)
3. Fields are in each submission's `data`. The latest submission per email wins.

It needs a **Netlify personal access token**, which hasn't been created. Aaron would make it (Netlify → User settings → Applications → Personal access tokens) and store it as a secret on whatever runs the weekly job. Netlify Forms has no unsubscribe or suppression list, so unsubscribes need their own store: the email provider's suppression list, or a small Netlify Function. Netlify Forms also doesn't confirm addresses, so a confirmation email (double opt-in) is recommended before the first digest.

## Where the weekly job could run (TBD)
A scheduled Netlify Function (Sunday ~9 PM ET fetch, Monday 7 AM ET send) needs the script ported to JS or a Python runtime. Other options: a GitHub Actions cron, or this box on a routine. Note that cron schedules run in UTC, so allow for daylight saving time.
