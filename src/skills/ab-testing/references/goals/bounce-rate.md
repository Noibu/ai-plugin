# Goal: Reduce bounce rate on a page (only once the catalogue has a bounce metric)

Read in the readiness message, once this is the goal (`references/site-validation.md`, "Which files each goal reads"). Query numbers are the battery's (`references/noibu-query-battery.md`).

**Decisive results.** The landing bounce query (optional list) as the baseline, for the chosen page or page group by device; #5 scroll reach, duration and exits on those pages (what the median lander sees before leaving); #9 clicks on the landing page (popup dismissals vs navigation); #10 for the page's paid-cold cohort.

**Optional query in Batch 2.** Landing bounce query (always, for this goal); Mobile web vitals on the landing pages (slow LCP is a common bounce cause, and a "Fix first" note rather than a test).

**Site read (Batch B).** The top landing page in the goal's group from the landing bounce query → `read_pdp.js` or `read_collection.js`; the homepage needs no extra read. Note what is above the fold on first load: popups, consent banner, hero, and the first link to another page. No cart path.

## The landing bounce query

Sessions groupBy [LANDING_URL, DEVICE_TYPE]: COUNT, predefined BOUNCE_RATE, orderBy COUNT desc, limit 25; for a page-group goal, add a filter LANDING_URL STARTS_WITH the group's path (`/products/`, `/collections/`); for the homepage, LANDING_URL EQUALS `/`. The highest-traffic landing pages with the worst bounce, per device, are where candidates come from.

`{"measures":[{"aggregate":{"measureFunc":"COUNT","target":{"field":"SESSION_ID"},"measureAlias":"sessions"}},{"predefined":{"measure":"BOUNCE_RATE","measureAlias":"bounce"}}],"filters":[{"fieldFilter":{"fieldName":"LANDING_URL","operator":"STARTS_WITH","comparisonValues":["/products/"]}}],"groupBy":{"fieldSegments":["LANDING_URL","DEVICE_TYPE"]},"orderBy":{"measureAlias":"sessions","direction":"DESCENDING"},"limit":25}`
