# Internal notes: weekly digest (do not deploy)

Residents sign up on our app. Our app sends the digest weekly, not throughout the week and not as real-time notices.

The weekly digest covers the resident’s home area and any child’s daycare or school they add (up to two extra places). Both topics — registry changes and the crime digest — apply to every location on the sign-up. Daycares and schools on the digest are Lapeer County places only.

## Coverage and pull

One weekly Offenders.io ZIP pull of Lapeer County’s 11 residential ZIPs, then filter the results locally by the chosen radius around each subscriber’s home and any daycare or school they added. No extra per-location Offenders.io searches. Each weekly pull is diffed against the prior week for new, removed or changed records.

Lapeer County residential ZIPs in the weekly pull:

- 48003 Almont
- 48412 Attica
- 48421 Columbiaville
- 48428 Dryden
- 48444 Imlay City
- 48446 Lapeer
- 48455 Metamora
- 48461 North Branch
- 48464 Otter Lake
- 48727 Clifford
- 48760 Silverwood

Hadley 48440 is PO-box only and is not included.

Estimated volume: 11 ZIPs × 1 weekly lookup ≈ 48 calls/month, which fits within Offenders.io’s 50 free calls per month, then $0.20/call. Adding subscribers or daycares does not add Offenders.io calls, because radius filtering is done locally on that same county pull. This is an estimate. Page size (whether one ZIP search is one billed call or paginates) has not been verified.

If a ZIP pull does not return coordinates, home and daycare locations would need geocoding from their addresses so the radius filter can be applied locally. If the resident used Find my location, home_lat and home_lng can be used instead. Registry-section sends stay disabled until Offenders.io confirms in writing that it has Michigan written permission for redistribution, plus legal review. No addresses go into emails. No offender names, photos, addresses or tiers in emails or on the site without that license.

## Find my location

The “Find my location” button on the digest form calls navigator.geolocation only when the resident clicks it. One OpenStreetMap Nominatim reverse-geocode request is made per click (identified by the site as the Referer; browser User-Agent cannot be customized from the page). If reverse geocoding fails, home_lat and home_lng are still stored and the form shows “Location found.” Results are checked against Lapeer County (ZIP, town, county name, or bounding box). Out-of-county results are not kept.

## Registry-section sends are disabled

Registry-section SENDS ARE DISABLED until Offenders.io confirms in writing that it has Michigan written permission for redistribution, plus legal review.

## FCRA

Offenders.io data (and this site) is subject to the Fair Credit Reporting Act restriction: this is not a consumer reporting agency and the data may not be used to screen employees, tenants, babysitters, childcare providers or for any other FCRA purpose. A daycare or school on the digest is a place only, never a check on a person.

## Form

Netlify form name: `weekly-digest`. Fields include email, optional home_street, zip_or_town (Lapeer County), optional home_lat and home_lng, radius_miles (0.5, 1 or 2; default 1), daycare_1, daycare_2 (name and address of optional extra Lapeer County places), and checkboxes include_registry and include_crime. Home and the daycare picker are limited to Lapeer County. The site collects sign-ups now; registry content must not be emailed until the permission and legal review above are complete.
