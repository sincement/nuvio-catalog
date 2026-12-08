# Hosted beta deployment

This is an experimental hosted public-beta alternative to the existing GitHub Pages template. Do not open public registration until refresh-token rotation, Nuvio policies, abuse limits, deletion, logging, and failure recovery have been reviewed and tested.

From a local checkout, run these commands from the worker directory with Node.js and npm installed:

    npx wrangler login
    npx wrangler deploy
    npx wrangler secret put SESSION_KEY
    npx wrangler secret put BETA_CODE

Generate SESSION_KEY locally using Node.js:

    node -e "console.log(require('node:crypto').randomBytes(32).toString('base64'))"

Use a separate long random invitation code for BETA_CODE. Never commit either value. Wrangler creates the SQLite Durable Object binding via the migration and provisions the custom domain library-api.3hpm.ca if the zone belongs to the authorized Cloudflare account. Check for conflicting DNS records before deployment. Leave HOSTED_ENABLED=no until ready to test; then change it to yes in wrangler.toml and redeploy.

The public page is served separately by GitHub Pages. No credentials should be entered before the Worker health endpoint reports the beta enabled. Test only with your own account first. Confirm login, all six rows, pagination, additions/removals after the five-minute cache, refresh after access-token expiry, concurrent requests, deletion and expired sessions. Extended maintainer testing showed continued catalog updates without reauthentication; direct confirmation of refresh-token rotation remains outstanding.

Passwords are forwarded for initial login and are not intentionally stored. Session tokens and cached snapshots are encrypted with AES-GCM. Secret installation URLs grant catalog access; separate management keys authorize deletion. Do not log URLs, tokens, request bodies or headers. Review Cloudflare platform logs and retention independently; encryption does not protect against the operator or a compromised runtime. Sessions are removed after about 30 days without successful refresh. Deleting a hosted installation does not revoke upstream tokens or guarantee removal of external caches.

No signup, billing or availability guarantees. Registration is limited to five attempts per IP per rolling 60 seconds and 30 validated registration attempts globally per rolling 60 seconds. Limits use a separate SQLite Durable Object, hashed IP keys and short-lived counters. Public registration requires server-verified Turnstile; invitation mode remains available as a fallback. These controls do not constitute comprehensive public abuse protection; validate the migration and limits before broader testing. The GitHub option remains unchanged.

## Deletion smoke test

Create a separate temporary installation with your own account and one catalog. Save its manifest URL and management key, distinct from your normal installation. Open the temporary manifest and catalog URL to confirm they work. On the Quick Install page, attempt deletion with an incorrect management key and confirm the manifest still works. Then delete using the correct temporary management key. Reload the temporary manifest and catalog endpoints; both should return HTTP 404. Verify your original installation still works. Do not share either installation URL or management key in reports. This checks hosted deletion only, not upstream token revocation or external caches.

## Rate-limit smoke test

During private testing, submit six configuration attempts with an intentionally incorrect invitation code within any 60-second period from one network. The first five should return HTTP 403 and the sixth HTTP 429, assuming no earlier requests during the preceding 60 seconds. No Nuvio login should occur. Wait at least 60 seconds after the last accepted attempt before normal registration. Do not use real credentials for this negative test.

## Public beta rollout

Create a managed Cloudflare Turnstile widget restricted to library.3hpm.ca (no pre-clearance). Store its public site key as TURNSTILE_SITE_KEY and its secret key as TURNSTILE_SECRET_KEY (Secret). The Worker validates the token using Siteverify and checks hostname and action (register). Keep REGISTRATION_MODE=invite until both keys are configured and the new site is deployed. Change REGISTRATION_MODE to public to test without an invitation; set REGISTRATION_ENABLED=no to pause registrations without affecting manifests or catalog reads. Set invite to roll back. Wrangler configuration now defaults to public. REGISTRATION_ENABLED is dashboard-managed and omitted from the TOML so keep_vars preserves the pause setting; verify live variables after every deployment. A subsequent deployment can restore public mode, so use REGISTRATION_ENABLED=no for a persistent pause. Do not remove BETA_CODE during rollout. Test missing/invalid/replayed Turnstile tokens, normal registration, rate limit release and incorrect deletion key rejection before announcing public availability. Confirm Nuvio permits this hosted use and review platform quotas and retention.

Aggregate creation and explicit deletion counts start with this release, are best-effort, and do not represent unique or active users. Configure optional STATS_KEY as a separate random Secret. To read totals, open https://library.3hpm.ca/stats.html and enter the dedicated STATS_KEY, or send GET /admin/stats with Authorization: Bearer followed by that secret. Never place secrets in URLs. Counts do not store identifiers; automatic expiry and historical installations are not included.

## Final operator checks

Initial public registration and Turnstile success were demonstrated in Chrome. Before promoting the service, confirm that REGISTRATION_ENABLED=no blocks new registrations while an existing catalog and deletion remain functional; restore yes only after verifying. Confirm the statistics endpoint rejects missing and incorrect access keys, and compare creation and deletion counts before and after an isolated temporary installation. Verify rate limit recovery, rejection of missing/invalid/replayed Turnstile tokens and incorrect management keys. Review Nuvio permission for hosted authentication and applicable privacy obligations. Never include credentials, session tokens, full manifest URLs or management keys in screenshots or reports.
