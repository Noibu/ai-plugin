# Stack trace classification — Magento / Adobe Commerce

## Merchant code (fixable)
- `pub/static/frontend/[Vendor]/[ThemeName]/` — merchant's custom theme
- `app/design/frontend/[Vendor]/[ThemeName]/` — theme source files
- Custom modules in `app/code/[Vendor]/` — merchant or agency-built modules

## Platform code (not fixable by merchant)
- `pub/static/frontend/Magento/` — Magento core frontend modules
- `lib/web/` — Magento core JS libraries
- `pub/static/adminhtml/` — admin panel code
- `vendor/magento/` — Magento core (Composer-installed)

## Vendor code (share with vendor)
- `vendor/[ThirdParty]/` — third-party extensions installed via Composer
- Any external CDN scripts not matching the store domain

## Telemetry (discard)
Analytics, pixel, and beacon scripts — non-actionable, discard silently:
- `connect.facebook.net/` — Meta Pixel
- `www.google-analytics.com/` — Google Analytics
- `cdn.heapanalytics.com/` — Heap
- `js.posthog.com/` — PostHog
- `snap.licdn.com/` — LinkedIn Insight Tag
- `sc-static.net/` — Snapchat Pixel
- `bat.bing.com/` — Microsoft/Bing Ads
- `cdn.segment.com/` — Segment
- `cdn.amplitude.com/` — Amplitude
- `analytics.tiktok.com/` — TikTok Pixel
- `omtrdc.net/` — Adobe Analytics (common on Adobe Commerce)
- `demdex.net/` — Adobe Audience Manager

## HTTP errors without JS stack traces
Classify by the request URL's host:
- **First-party** — relative URL, or host is the store's own domain (with or without `www.`, or any subdomain of it) → **Fixable, always**, whatever the path or status code. This includes platform-served paths on the store domain (e.g. storefront APIs, cart and checkout endpoints, `/cdn-cgi/*` bot-protection paths) and 403, 404, 429 and 5XX responses. Never discard a first-party request URL as Platform.
- **Third-party host** → Telemetry (hosts listed above) → discard; known platform host that is not the store's domain → Platform → discard; any other host → Vendor.

Generic HTTP errors (message/signature `HTTP Error`) and status 0 / network failures are excluded at query time.
