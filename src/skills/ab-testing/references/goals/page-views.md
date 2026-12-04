# Goal: Increase page views (product pages, collection pages, or one page)

Read in the readiness message, once this is the goal (`references/site-validation.md`, "Which files each goal reads"). Query numbers are the battery's (`references/noibu-query-battery.md`).

## Product page views (Viewed page: page group Product)

**Decisive results.** #8 Product-group reach as the baseline; #5 collection and homepage exits and scroll reach; #9 clicks on the top collection page (sort, filters, cards, quick-add).

**Optional query in Batch 2.** Search cohort (below).

**Site read (Batch B).** Scripts: `read_collection.js`. Top collection page by visits → `read_collection.js`. Add `read_pdp.js` on the top product page when #5 shows product pages as exits.

## Collection page views (Viewed page: page group Collection)

**Decisive results.** #8 Collection-group reach as the baseline; #5 homepage scroll reach vs where collection links sit; #10 landing attribution for cold traffic that never reaches a collection.

**Optional query in Batch 2.** Search cohort (below).

**Site read (Batch B).** Scripts: `read_collection.js`. Top collection page by visits → `read_collection.js`.

## Viewed page: \<URL\>

**Decisive results.** #5 for that URL and the pages that link to it; #9 clicks on the top linking page; #10 for that URL when it is a landing page.

**Optional query in Batch 2.** None.

**Site read (Batch B).** One call on that URL with the script that fits it: `read_pdp.js` for a product, `read_collection.js` for a listing, otherwise one `find` for the element the goal is about.

## The search cohort query

Sessions filtered SEARCH_COUNT ≥ 1, groupBy DEVICE_TYPE: COUNT, CONVERSION_RATE, and a filtered UNIQ(SESSION_ID) at CONVERSION_FUNNEL_DEPTH ≥ 1. If it returns zero rows, search is not instrumented on this domain; drop all search candidates without comment.

`{"measures":[{"aggregate":{"measureFunc":"COUNT","target":{"field":"SESSION_ID"},"measureAlias":"sessions"}},{"predefined":{"measure":"CONVERSION_RATE","measureAlias":"cr"}},{"aggregate":{"measureFunc":"UNIQ","target":{"field":"SESSION_ID"},"measureAlias":"atcSessions","filters":[{"fieldName":"CONVERSION_FUNNEL_DEPTH","operator":"GREATER_THAN_OR_EQUALS","comparisonValues":["1"]}]}}],"filters":[{"fieldFilter":{"fieldName":"SEARCH_COUNT","operator":"GREATER_THAN_OR_EQUALS","comparisonValues":["1"]}}],"groupBy":{"fieldSegments":["DEVICE_TYPE"]},"orderBy":{"measureAlias":"sessions","direction":"DESCENDING"},"limit":10}`
