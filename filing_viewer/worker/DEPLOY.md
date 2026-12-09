# Filing viewer Worker deployment

The hosted filing viewer calls this Worker for SEC filer search, filing metadata, and original filing documents. The Worker caches SEC responses as objects in a private R2 bucket.

Foreign issuer earnings search uses the SEC EDGAR full text endpoint for matching 6-K filings. The default phrase is `"financial results"`; visitors can change it in the filing sidebar. Results are cached for one day and each 100-hit page counts toward the SEC download quota.

1. Create an R2 bucket named `stock-topics-filings`. If using another name, update `bucket_name` in `wrangler.toml`. Set `ALLOWED_ORIGIN` to the exact origin of the hosted site.
2. From this directory, run `npx wrangler login`, then `npx wrangler deploy`. Run `npx wrangler secret put SEC_USER_AGENT` and enter your real name and email. Setting the secret deploys a new Worker version.
3. Set `window.FILINGS_API_BASE` in `../../filings/config.js` to the deployed Worker URL, then publish the site. Until this is set, hosted search stays disabled.

## Worker Preview

The `previews` configuration uses a separate R2 bucket and rate-limit namespaces. Create the bucket with `npx wrangler r2 bucket create stock-topics-filings-preview`, then run `npx wrangler preview` from this directory with Wrangler 4.135.0 or newer. Previews do not inherit production secrets: set the SEC identity for the Preview with `npx wrangler preview secret put SEC_USER_AGENT` (or use `npx wrangler preview base-config secret put SEC_USER_AGENT` for future Previews). The Preview's Durable Object storage is isolated automatically. If you call the Preview API from another site origin, add that origin to `previews.vars.ALLOWED_ORIGIN` in `wrangler.toml`.

The Worker allows at most 50 SEC downloads or refreshes and 2,000 filing API requests per UTC day across all visitors and Cloudflare locations. A SQLite-backed Durable Object enforces both quotas. Cached objects remain readable after the SEC download quota is reached, until the filing API request quota is reached. Each SEC response is limited to 30 MB before it can be stored. Change `MAX_SEC_DOWNLOADS_PER_DAY`, `MAX_REQUESTS_PER_DAY`, and `MAX_SEC_OBJECT_BYTES` in `wrangler.toml` if needed.

The separate request limits are 5 searches per minute per client IP, 120 archive reads per minute per client IP, and 180 total requests per minute per Cloudflare location. Excess requests return HTTP 429 before an R2 read. Cloudflare's request limits are approximate and location based; the daily SEC download quota is global. SEC may reject requests from a cloud network with HTTP 403; test a ticker and filing after deployment. [SEC fair access guidance](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) asks clients to identify themselves and stay under 10 requests per second.
