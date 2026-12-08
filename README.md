# Nuvio Library Catalog by 3HPM

**Your library. Your home screen.** · v0.3.0 · Public beta

[Official project website](https://library.3hpm.ca/) · [Quick Install](https://library.3hpm.ca/quick-install.html) · [Self-Hosted Install](https://github.com/chreid1973/nuvio-library-catalog/generate)
.
Turn your cloud-synced Nuvio library into six home screen catalogs. Choose the hosted Quick Install service or independently deploy your own catalogs using GitHub Pages. Neither method requires Docker, coding or an extra tracking account.

| Catalog | Default order |
| --- | --- |
| My Movies / My Series | Alphabetical A–Z, ignoring leading The, A and An |
| Recently Added Movies / Series | Newest additions first (up to 100 each) |
| Random Movies / Series | Shuffled each successful sync |

## Choose your installation method

| Feature | Quick Install (hosted) | Self-Hosted (GitHub Pages) |
| --- | --- | --- |
| Availability | Public beta, subject to availability | Open to everyone |
| GitHub account | Not required | Required |
| Refresh | On demand, five-minute Worker cache | Hourly, best effort |
| Catalog selection | Choose individual catalogs | All six |
| Profile selection | 1–6 | 1–6 |
| Library visibility | Anyone with secret manifest URL | Public |
| Authentication | Encrypted session tokens held by 3HPM | Credentials in your own GitHub Actions secrets |

Both methods have been installed successfully on Nuvio Mobile and Android TV. The latest source ignores leading English articles when sorting titles; existing self-hosted copies need the updated script.

## Quick Install (hosted public beta)

Open the [configuration wizard](https://library.3hpm.ca/quick-install.html). Complete Cloudflare Turnstile human verification and enter your Nuvio email/password, select your profile, sorting and catalogs, and accept the hosted-session disclosure. Generate the manifest and copy its URL into Nuvio's add-on installer. Save the separate management key securely to delete your installation later. Do not share either value.

The Worker refreshes your library on demand after its five-minute cache expires. Nuvio's own cloud sync and client caching may delay visible changes. Additions, removals and article-insensitive sorting have been demonstrated in live testing. No new manifest is needed for routine library changes.

> **Hosted privacy:** Your password is forwarded over HTTPS through the 3HPM Worker to Nuvio for initial login and is not intentionally retained. Access and refresh tokens are encrypted at rest, but grant broader account access than library retrieval; the service operator controls the encryption key. Anyone with your secret manifest URL can read your catalogs. The hosted configuration page supports deletion with your management key. Deletion does not necessarily revoke upstream tokens or erase external caches. Inactive sessions are designed to expire after roughly 30 days without a successful library refresh. Successful deletion, isolation and per-IP rate limiting have been live-tested, and extended use demonstrated authentication continuity. Public registration with Turnstile has passed an initial successful setup test. Remaining checks include token replay rejection, the global rate limit, pause/resume and upstream token rotation. Aggregate creation and deletion counters contain no account identifiers.

For maintainers, see the [Worker deployment guide](worker/README.md). No Cloudflare account is required for hosted users.

## Self-Hosted Install (GitHub Pages)

Changes to your Nuvio library are picked up automatically every hour, subject to GitHub scheduling and Nuvio caching.

### Before you start (self-hosted)

You need a free GitHub account and a Nuvio cloud account that supports email/password login. Social-only login is not supported.

> **Privacy and security:** Your published catalog is public, including saved titles, content IDs, release information and permitted poster URLs. Do not use this project if you want your library to remain private. Your Nuvio email/password belong only in your own repository's Actions secrets, never in source files, variables, screenshots or issue reports. Review the source first: the credentials grant account access beyond the read-only operation this script performs. 3HPM does not receive your credentials through this deployment. Anyone with write access to your workflow could change it, so keep control of your repository.

## Quick setup (no coding)

### 1. Make your own copy

Sign in to GitHub and open the [source repository](https://github.com/chreid1973/nuvio-library-catalog). Choose **Use this template → Create a new repository** if available; otherwise choose **Fork → Create fork**. Name it `nuvio-library-catalog` and make it public. Do not download or upload a ZIP: copying the repository preserves all hidden workflow files.

All remaining settings must be changed in **your copy**, not the original 3HPM repository. Public repositories are required for free GitHub Pages hosting; making your repository private does not make its published catalog private.

### 2. Add your Nuvio login

In your repository, open **Settings → Secrets and variables → Actions → Secrets**. On mobile, Settings may be under **More**. Select **New repository secret**, enter the name and value, and save. Repeat for both entries:

| Secret name | Value |
| --- | --- |
| `NUVIO_EMAIL` | Your Nuvio account email |
| `NUVIO_PASSWORD` | Your Nuvio account password |

### 3. Allow public publishing

On the same Actions settings page select the **Variables** tab, then **New repository variable**.

Name: `PUBLIC_LIBRARY`  
Value: `yes`

This is required and confirms that you understand your library will be public.

No other variables are required for a first-profile library and alphabetical sorting.

### 4. Enable free hosting

Open **Settings → Pages → Build and deployment → Source**. Select **GitHub Actions**. Do not configure Jekyll or Static HTML: the project already includes its own workflow.

### 5. Publish your catalog

Open the **Actions** tab. If GitHub asks you to enable workflows, do so. Select **Sync and deploy library → Run workflow → main → Run workflow**. On mobile, use the sidebar icon beside All workflows if necessary.

Open the new run and check that both **build** and **deploy** finish successfully. The deployment link opens your personal installation page in your own repository. The official 3HPM repository publishes only the public project website, without any personal manifest or catalog data. Alternatively, open Settings → Pages to find your site URL.

### 6. Install in Nuvio

On your installation page select **Copy manifest URL**. Paste it into Nuvio's add-on installer. Enable and reorder the six catalog rows in Nuvio's home screen settings as desired.

Example manifest: `https://YOUR-USERNAME.github.io/nuvio-library-catalog/manifest.json`. Replace YOUR-USERNAME with your GitHub username (and the repository name if you chose a different one).

## Optional preferences (self-hosted)

Use **Settings → Secrets and variables → Actions → Variables**.

| Variable | Default | Options |
| --- | --- | --- |
| `NUVIO_PROFILE_ID` | `1` | Profile IDs 1–6 |
| `CATALOG_SORT` | `title` | `title` (A–Z), `recent`, `oldest`, `release` |

Sorting affects only My Movies and My Series. Recently Added and Random catalogs keep their respective ordering. Existing repositories with an explicit sorting variable retain that preference.

## Optional: organize with Nuvio Collections

Create a Movies collection containing My Movies, Recently Added Movies and Random Movies, and a Series collection containing My Series, Recently Added Series and Random Series. This groups six catalog rows into two convenient library cards with tabbed navigation. BingeCat can optionally provide custom collection artwork and backgrounds. Neither Collections nor BingeCat is required for the add-on to work.

See the [official website](https://library.3hpm.ca/) for the Collections demonstration.

## Troubleshooting

**Hosted setup fails:** Confirm that registration is open, Turnstile succeeds and your Nuvio email/password login works. If verification fails, reload and try again. Use the stage-specific error message to report the issue, without sharing credentials, manifest URLs or management keys.

**Hosted changes not showing:** Allow the five-minute Worker cache to expire and reopen Nuvio. Client caching and cloud synchronization can delay changes.

**No workflow visible:** Enable Actions if prompted and confirm that the repository includes `.github/workflows/sync.yml`.

**Build fails:** Open the failed run, choose build, and expand the failed step. Check the two secret names, PUBLIC_LIBRARY=yes, and that your Nuvio password login works. Never share your credentials or unredacted sensitive logs.

**Deploy fails:** Verify that Settings → Pages uses GitHub Actions, not Deploy from a branch.

**Missing titles:** Ensure Nuvio cloud sync is enabled, check the profile ID, and run a manual sync. Only IMDb and TMDB content IDs are supported.

**Missing posters:** The project accepts recognized public TMDB, MetaHub and IMDb/Amazon image URLs and uses an IMDb-based fallback. Other artwork URLs are omitted to avoid leaking private add-on credentials. Some posters may still be unavailable.

**Changes not showing:** Run the workflow manually, then reopen Nuvio. Client caching can delay updates. GitHub can disable public repository schedules after 60 days of inactivity; re-enable the workflow if necessary.

## Beta limitations

Live installation and poster rendering have been demonstrated on Mobile and Android TV. Hosted public beta has passed initial successful registration testing; additional security, load and authentication renewal validation remains outstanding. Registration may be paused without disabling existing installations. Not every profile, ID format, device, pagination pattern or authentication method has been tested. This add-on provides catalogs only; your existing add-ons supply metadata and streams. For the GitHub Pages method, failed syncs do not replace the last successful site. Successful empty libraries publish empty rows. Removing a Pages deployment does not guarantee removal of external copies or caches.

## References and credits

- [NuvioTV](https://github.com/NuvioMedia/NuvioTV)
- [Nuvio Library Catalog API reference implementation](https://github.com/nayan8teen/nuvio_library_catalog)
- [Stremio static add-on example](https://github.com/Stremio/stremio-static-addon-example)
- [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

Built by [3 Hole Punch Media](https://3hpm.ca/). Independent project, not affiliated with Nuvio.
