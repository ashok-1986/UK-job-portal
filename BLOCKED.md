# What is still blocked

State on 5 Dec 2026, after the Pre-MVP foundation (plan items 2 to 7). Each line names what it waits on.

## Waiting on the adviser

- **Target roles of the 10 students already served.** This is the only input the Phase 0 gate needs: run the index against those 10 students and check it reproduces the adviser's hand-made shortlists. Until it arrives, `data/soc/*.csv` ship with headers only, and role discovery is not built.
- **The personality or aptitude test link.** It decides whether the add-on slot is filled or dropped. The site does not use the word "psychometric" anywhere, and a test guards that.

## Waiting on a founder decision

- **Product name and domain.** The wordmark is plain text until then. The domain also decides HSTS preload, which is hard to undo, so it is off (`security.W021` is silenced with a comment).
- **Hosting, region and the weekly scheduler.** The worker is a CLI command; the README gives the cron line.
- **Email provider.** Prod reads SMTP settings from env vars; dev prints emails to the console.
- **Payment and the merchant of record.** `orders` and `entitlements` exist as schema only.
- **Part-time data source.** Part-time sign-ups are kept as profiles and land on the waitlist page.

## Waiting on outside review

- **Solicitor review of `content/legal_copy.toml`.** It is marked `status = "draft"`.
- **Privacy policy and audit-log retention period.** The audit log holds no emails or passwords, but nothing deletes old rows yet.

## Open questions

- **Is there a PRD?** None was in the folder, so the security rules came from the session brief. If one exists, it needs reconciling with `PLAN.md`.
- **CI is unproven.** `.github/workflows/ci.yml` runs only once the repo is pushed to GitHub. No remote has been created.
