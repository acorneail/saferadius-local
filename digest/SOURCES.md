# SafeRadius Local weekly digest: sources (checked Wed Nov 18, 2026, ~10:15–10:30 PM ET)

Internal research, not legal advice. Each source's robots.txt was fetched, and its terms were read where a terms page could be found. Our fetcher identifies itself as `SafeRadiusLocalDigest/0.1 (+https://saferadiuslocal.com; weekly headline digest)`, obeys robots.txt, waits 2 s between requests to a host, and runs once a week (Sunday night ET).

What we keep per item: **headline (unchanged), source name, date, canonical link, and a town/area tag.** No article text, photos, names or addresses are stored or emailed. Each item ends with a **"Read the full description →"** link to the original article or press release (Aaron, Nov 18: items must link to a description).

## Used

| Source | How | Why it's OK |
|---|---|---|
| **The County Press** (countypress.com; Lapeer County's paper; thecountypress.mihomepaper.com is an old mirror) | Official WordPress RSS feed `https://countypress.com/category/news/feed/`, paged (`?paged=N`) back 7 days | robots.txt allows everything except `/wp-admin/` for all agents (blocks only Meta's AI crawlers). The publisher offers the RSS feed for syndication. The site's "Terms Of Service" footer link is broken (points to an image page), so no terms could be read. Headline + link back is the use RSS exists for. **Recommend emailing The County Press to confirm they're fine with it (draft for Aaron's approval).** The server drops TLS connections intermittently, so the script retries with backoff. |
| **City of Lapeer official news** (ci.lapeer.mi.us/newslist.php) | Reads the public news list (one page per week); headline + link to the city's own post | Government page, no robots.txt (404 = no rules). The list has **no dates**, so the script records when each post first appears and shows "first listed {date}". The first run (Nov 18) recorded the 39 existing posts as a baseline and includes none of them, so old posts are never presented as new. |

## Rejected or link-out only

| Source | Finding | Status |
|---|---|---|
| **Google News RSS** (news.google.com/rss/search) | robots.txt has `Disallow: /` for all agents, allowing only the home, topics, publications and stories paths. `/rss` is not allowed. Item links are Google redirect URLs, not the canonical article. | **Rejected** (robots.txt) |
| **WNEM TV5** (Gray Media) | RSS exists (`/arc/outboundfeeds/rss/`), but Gray's Terms of Use (eff. July 1, 2026) forbid using "any automated system… to access, collect, copy, index, store, reproduce" content without written consent, and forbid linking to GLM content on third-party sites outside personal use. | **Rejected** without Gray's written OK |
| **MLive / Flint Journal** (Advance Local) | RSS exists, but the User Agreement (Aug 1, 2024) limits use to "personal, non-commercial use" and forbids automated processes, "periodic caching" and aggregation. | **Rejected** without written OK |
| **ABC12 WJRT** (Allen Media) | TownNews RSS exists, but the Terms of Use (eff. June 1, 2024) say "lawful, non-commercial purposes only", and RSS content is subject to the same terms (no reproduce/publish/transmit). Also rate-limited us (429) on the first try. | **Rejected** for now; ask Allen Media first |
| **Michigan State Police news** (michigan.gov/mspnewsroom) | michigan.gov returns **403** to our identified client, robots.txt included. No public RSS found. GovDelivery bulletin RSS returned 406. | **Not automated.** Don't get around the block. Link-out only, or ask MSP about a feed. |
| **Lapeer County Sheriff** (lapeercountymi.gov/departments/sheriff/) | No news page or feed on the county site. News goes out on Facebook and the OCV mobile app. The County Press runs the police-incident roundups. | **No feed** (covered through The County Press) |
| **Imlay City** (imlaycity.org) | WordPress `/feed/` has 0 items. Police notices go through Nixle. | **Nothing to pull.** Point residents to Imlay City's Nixle. |
| **Tri-County Times** | tricountytimes.com now redirects to an unrelated paper (amestrib.com). | **Rejected** (defunct) |
| Facebook pages (sheriff, city PD) | Meta terms forbid automated collection. | **Rejected** |

## Filtering rules in build_digest.py
- **Public safety only:** police, sheriff, crash, fire, arrest, court, scam, missing person, health outbreak, road closure and similar. Community events that mention a fire department (parade, gala, fundraiser and so on) are left out.
- **Lapeer County only:** items naming only an outside place (Otisville, Flint, Oxford and others) are dropped and logged. Items are tagged to one of the 11 ZIP towns. Township names map to the nearest ZIP town. Anything else is "Lapeer County (countywide)".
- **Hold for review, not emailed:** headlines that look like they contain a person's name, a street address, or alarming words. We never rewrite publisher headlines, so these need a human decision. They're listed under `held_for_review` in the data JSON.
- **Duplicates:** removed by canonical URL (tracking parameters stripped) and normalized headline.
