# SafeRadius Local: crime-alert sources and terms (research, Nov 17, 2026)

Checked Tue Nov 17, 2026, about 2:00–2:30 PM ET. Each terms page was read directly (WebFetch, curl, or a headless browser) unless noted. Quotes are copied from the page. This is research, not legal advice. Nothing was contacted, signed up for, or scraped beyond reading public terms and robots pages, plus a 2-row sample query of Detroit's public open-data API to confirm its fields.

**Status key:** **Allowed** = terms permit automated reuse for our alerts · **Link-out only** = OK to link or name the source, but don't pull or republish its data · **Prohibited** = terms forbid our use · **Unclear** = no clear terms found; ask the owner before any automated use.

Hidden-instruction check: none of the pages read contained instructions aimed at AI agents. Nothing on any page was acted on.

## Summary table

| # | Source | URL | Data available | Terms status |
|---|---|---|---|---|
| 1 | **Detroit Open Data Portal: RMS Crime Incidents (DPD)** | https://data.detroitmi.gov/datasets/rms-crime-incidents · API: https://services2.arcgis.com/qvkbeam7Wirps6zC/arcgis/rest/services/RMS_Crime_Incidents/FeatureServer/0 | Every DPD offense since Dec 2016, **updated daily**. Fields: offense category and description, occurred date/time, **nearest intersection** (not an address), precinct, neighborhood, council district, ZIP, census block, lat/long, case status | **Allowed (likely); confirm license.** The portal states its data can be "redistributed and re-used". The dataset's own license field is blank. |
| 2 | **CLEMIS Public Crime Search** (Oakland County agencies, incl. Troy, Rochester Hills/OCSO, Novi) | https://experience.arcgis.com/experience/a945468523494efe97f8ab28d689f6dd/page/Map/?views=Where | Approved reported crimes by type, date and city; 6-month window; updated daily; it has its **own resident email alerts** | **Unclear → link-out only for now.** No license or terms on the item. Oakland County's site terms limit reuse to "informational or personal use only". |
| 3 | **Oakland County Sheriff / Oakland County news** | https://www.oaklandcountymi.gov/government/sheriff · https://www.oakgov.com/government/news | Press releases (not an incident log). The sheriff page links to CLEMIS and transparency dashboards. | **Link-out only** (headline, date, link). The terms forbid reproducing site content. |
| 4 | **Detroit Police Department news** | https://detroitmi.gov/news · DPD Public Info https://detroitmi.gov/node/9836 | Press releases, crime-stat announcements | **Unclear → link-out only.** The site sits behind a Cloudflare bot check and its terms couldn't be read. Headline + link is standard practice. |
| 5 | **Macomb County Sheriff** | https://www.macombgov.org/departments/sheriffs-office (news under /departments/sheriffs-office/news/…) | Press releases, transparency dashboard. No public incident log found. | **Unclear → link-out only.** The news index URL returned 404, and the site terms weren't found on the pages read. |
| 6 | **Troy Police** | https://troymi.gov/departments/police/news_and_events.php | Links to CLEMIS and an arx transparency dashboard (yearly aggregates). Troy runs its own e-mail "Crime Alerts & News Releases" list. | **Link-out only.** No log of our own to pull. Point Troy residents to Troy PD's own list and CLEMIS. |
| 7 | **Rochester Hills** (policed by the OCSO Rochester Hills substation) | https://www.oakgov.com/government/sheriff/law-enforcement/substations/city-of-rochester-hills | Incidents appear in CLEMIS. Reports are available at the substation. | **Link-out only** (same as #2/#3) |
| 8 | **Lapeer County Sheriff / City of Lapeer PD** | https://lapeercountymi.gov/departments/sheriff/ | No incident log online. News goes out on Facebook. The County Press runs "Lapeer Police Department incidents" articles. | **Link-out only.** News headline + link to The County Press (publisher RSS, as on the site today). |
| 9 | **CrimeMapping.com** (CentralSquare / Omega Group) | https://www.crimemapping.com · terms: https://www.crimemapping.com/Home/TermsAndConditions | Agency-supplied incidents at block level, 180 days, daily updates. Has its own email alerts. Troy PD showed 579 records for Nov 10–16. | **Prohibited** for any pull or reuse. **Link-out only.** |
| 10 | **LexisNexis Community Crime Map** | https://communitycrimemap.com | Agency-supplied incidents at 100-block level | **Unclear → link-out only.** The site shows a "verify you are human" wall and no terms could be read. Agency pages describe it as a vendor-hosted view. |
| 11 | **SpotCrime** | https://spotcrime.com · terms: https://spotcrime.com/terms | Aggregated incidents and daily blotters (e.g., spotcrime.com/MI/Troy/daily-archive) | **Unclear → link-out only.** The terms page is only an Acceptable Use Policy, with no scraping clause. robots.txt blocks GPTBot. It's a private aggregator, so its data shouldn't be reused without a license. |
| 12 | **Citizen** (sp0n, Inc.) | https://citizen.com · terms: https://citizen.com/privacy/tos | User-sourced and scanner-derived incident alerts | **Prohibited** |
| 13 | **Broadcastify** (scanner audio) | https://www.broadcastify.com · terms: https://www.broadcastify.com/terms | Live scanner feeds by county (Oakland ctid 1289, Macomb 1276, Wayne 1308, Lapeer 1270, Genesee 1251, Livingston 1273) | **Prohibited** for capture, transcription, summarizing, alerting or embedding. **Link-out only** to their pages; the site does this. |
| 14 | **OpenMHz** (scanner audio) | https://openmhz.com · terms: https://openmhz.com/terms | Archived trunked-radio calls (30 days) for systems that contributors upload | **Link-out only.** Light reuse with credit is allowed, but no scraping, no API use without permission, and no commercial resale. No SE Michigan system was confirmed. |

## Quotes and citations

**1. Detroit Open Data: RMS Crime Incidents**
- Dataset description (ArcGIS item 8e532daeec1149879bd5e67fdd9c8be0, read via the ArcGIS REST API): "This data reflects criminal offenses reported in the City of Detroit that DPD was involved in from December 2016 to present … This data is updated daily." And: "Locations of incidents associated with each call are reported based on the nearest intersection to protect the privacy of individuals."
- Portal purpose, as quoted from data.detroitmi.gov in Detroit Community Tech's *Opening Data* guide (https://detroitcommunitytech.org/sites/default/files/librarypdfs/opening_data.pdf) and on Data Driven Detroit (https://datadrivendetroit.org/open-data-portals/): "The portal offers access to standardized data that can be easily retrieved, combined, downloaded, sorted, searched, analyzed, **redistributed and re-used** by individuals, business, researchers, journalists, developers, and government". Basis: Executive Order 2015-2 (Detroit GO DATA).
- Caveat: the dataset's `licenseInfo` field is **blank**. The about page (https://data.detroitmi.gov/pages/about-detroit-open-data) is JavaScript-rendered and returned no text to the fetch tool, so the quote above came from the two secondary pages that reproduce it. A third-party index (vizzie.org) reports that 97% of Detroit portal datasets declare no license. **Recommendation:** before launch, ask the City (the dataset contact is DPD Crime Data Analytics, CrimeIntelligenceBureau@detroitmi.gov, 313-596-2250, as listed in the dataset description) to confirm that reuse in free email alerts with attribution is fine. That message needs Aaron's OK first.
- Fields to **drop** in our pipeline: `case_id`, `report_number`, `crime_id`, exact lat/long (round to block or use `nearest_intersection` only). Filter out sensitive `offense_category` values (sex offenses, family/domestic, juvenile, and anything that could identify a victim).

**2–3, 7. CLEMIS / Oakland County**
- The CLEMIS Public Crime Search item (ArcGIS item a945468523494efe97f8ab28d689f6dd, owner `esorenson_CLEMIS`, public) has a **blank license and description**. Its Help page covers only map use.
- Oakland County Terms of Use (https://www.oakgov.com/government/terms-of-use): "Use of documents from this server is for informational or personal use only." "No modifications of any documents are made." Its link policy says a linking site "May not reproduce site content" and "Shall not create a frame … around any of the content". The page also has a separate "Open Data Terms of Use Agreement" for Access Oakland Open Data, but no crime-incident dataset was found there.
- **Recommendation:** link to CLEMIS and to its own "Receive Alerts" page for Oakland County visitors. Ask Oakland County CLEMIS (with Aaron's OK) whether a data feed or permission to summarize is possible.

**9. CrimeMapping.com Terms and Conditions** (Last Update: March 2016; the title says it covers the iOS "App", and it's the only terms link in the site footer)
- Prohibited uses include: "Any attempt to manually or systematically harvest, scrape, or accumulate criminal event information and/or data provided by the App and/or Omega Services for any purpose" and "Use of any component of the App and/or Omega Services for commercial use, business purposes, or in any other such manner with the intent of financial or monetary gain".
- FAQ (https://www.crimemapping.com/FAQ): "The original information provided by each law enforcement agency is exclusively owned by that agency."

**10. LexisNexis Community Crime Map.** communitycrimemap.com returned "Please verify you are human to continue." No terms were readable, so the status is unclear. Agency pages (for example, Douglas County, CO Sheriff: https://dcsheriff.net/community/search-neighborhood-crimes/) say it "compiles crime data using automated processes that are susceptible to error … The public is strongly cautioned not to rely upon this data". Treat it as a vendor product: link only.

**11. SpotCrime** (https://spotcrime.com/terms, titled "Acceptable Use Policy", tagline "Be nice with our data and website.")
- No explicit scraping clause. It prohibits "invasion of privacy, defamation, infringement of another person's copyright" and similar uses. robots.txt: `User-agent: GPTBot / Disallow: /`.
- It's a private aggregator, so the status is unclear. Don't pull its data without a written license.

**12. Citizen Terms of Use** (Last Updated: September 26, 2024)
- "(NOTE: scraping the Services without the prior consent of sp0n is expressly prohibited)".
- Users may not "access or search the Services or Content or download Content … through the use of any engine, software, tool, agent, device, or mechanism (including spiders, robots, crawlers, data mining tools, or the like)".
- Users may not "use the Services or Content that you did not post, or any portion thereof, for any editorial or commercial purpose or for the benefit of any third party".

**13. Broadcastify Terms and Conditions** (Last Updated: July 22, 2026; Section 9 was revised to cover automated access and AI)
- §9: "A Broadcastify account, including a Premium subscription, grants a personal, individual right to listen … It does not grant any right to access, retrieve, capture, store, or use Broadcastify audio, live feeds, recorded calls, archives, metadata, or any other content by programmatic, automated, or bulk means. Any such access requires a separate commercial license".
- The same section lists prohibited processing, including "translation, speech-to-text, summarization, classification, correlation, alerting, large language model (LLM) processing, or any other automated analysis", and "(d) Any redistribution, relay, rebroadcast, re-streaming, or embedding of Broadcastify live audio to or on behalf of any other person, application, website, device, or service". "A use does not become permitted because it is limited in scale, unpaid, or characterized as personal, hobby, educational … non-commercial".
- A commercial license is offered through the Broadcastify Developer Program (bcfy.io); pricing wasn't checked. Plain hyperlinks to Broadcastify's own listen pages aren't covered by these clauses, and that's all the site does.

**14. OpenMHz Terms of Service** (Last updated June 28, 2024)
- §3: "You may reuse Content … subject to the following conditions: Credit is given to OpenMHz … The Content is not provided en masse to others via scraping or other means … The Content is hosted by You and does not make use of OpenMHz's infrastructure. Linking to the OpenMHz website is acceptable, linking directly to the audio files is not."
- §4: "You agree not to sell, resell, or offer for any commercial purposes, any portion of OpenMHz."
- §5: "You may not use the API for any other purpose without explicit permission from OpenMHz."
- Note: openmhz.com's homepage sits behind a Cloudflare check; the terms page itself was readable.

## Recommendation: what to use first

1. **Detroit first, using the Detroit Open Data RMS Crime Incidents API.** It's the only source that is official, machine-readable, updated daily, already privacy-rounded to the nearest intersection, and published for reuse. Build the digest from `offense_category`, `nearest_intersection`/`neighborhood`, `incident_occurred_at`, and a link to the dataset. Drop case and report numbers, round coordinates, and exclude sensitive categories. Get the City to confirm the license before launch.
2. **Everywhere else, use a "police notices" digest from official press releases.** Show headline, agency, date and link only, from sheriff and city PD news pages and GovDelivery bulletins, plus local publisher RSS (already used on the site). This works today without scraping a crime map.
3. **Oakland County:** link to the CLEMIS Public Crime Search and its own email alerts now, the same way the site handles MSP alerts. In parallel, ask CLEMIS for permission or a feed (needs Aaron's OK).
4. **Scanner sources (Broadcastify, OpenMHz): link-out only.** Their terms forbid transcribing, summarizing or alerting from the audio. The site links to Broadcastify's county pages under "Want to listen live?".
5. **Don't use** CrimeMapping.com, Citizen, SpotCrime or LexisNexis Community Crime Map data without a written license.

Because of this, at launch "crime alerts" can only be incident-level for **Detroit**. Other towns would get police notices and press releases until an agency or CLEMIS agrees to share data. Aaron should decide whether that's enough for v1.
