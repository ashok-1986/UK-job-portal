# What is still blocked

State on 6 Dec 2026. Each line names what it waits on.

## Waiting on the adviser

- **Target roles of the 10 students already served.** This is the only input the Phase 0 gate needs: run the index against those 10 students and check it reproduces the adviser's hand-made shortlists. Role discovery was built before this arrived, on editorial degree and skill mappings that nobody has reviewed (see `data/soc/README.md`).
- **182 SOC mappings set aside for review.** They were written for SOC 2010 groups that SOC 2020 split or renamed. They are in `data/soc/review/`.
- **The personality or aptitude test link.** It decides whether the add-on slot is filled or dropped. The site does not use the word "psychometric" anywhere, and a test guards that.

## Waiting on a founder decision

- **How employers are linked to roles.** The shortlist cannot filter by role. It looks for words from the occupation title in the sponsor's visa route (`ShortlistService._filter_by_role`), and the register holds no occupation data, so most roles return 0 employers and any title with "worker" in it returns every Skilled Worker sponsor. Options: map Companies House SIC codes to SOC occupations (needs a mapping the adviser reviews), drop the role filter and filter by town and match band only, or pause the paid tiers. This blocks the pricing page, selling Single Scan (nothing enforces the free tier either: the shortlist is public) and the sponsor counts the occupation pages used to promise.
- **The adviser's name in git history.** It was removed from every file on 6 Dec, but older commits and the message of commit `cae1a2f` still contain it, and the GitHub repo is public. Removing it needs a history rewrite and force-push, or making the repo private.
- **Product name and domain.** The wordmark is plain text until then. The domain also decides HSTS preload, which is hard to undo, so it is off (`security.W021` is silenced with a comment).
- **Hosting, region and the weekly scheduler.** The privacy policy says the country will be named before launch. The reverse proxy must also cap request size: Django only checks a CV's size after the upload has arrived.
- **Email provider.** Prod reads SMTP settings from env vars; dev prints emails to the console.
- **Merchant of record.** SumUp checkout is built (`billing/views.py`), but `PRD.md` still lists Paddle or Lemon Squeezy, and no sandbox payment has been made.
- **Part-time data source.** Part-time mode uses an editorial list of SOC codes in `jobs/services.py`, not a data source.

## Waiting on outside review

- **Solicitor review of `content/legal_copy.toml` and `templates/legal/privacy.html`.** The legal copy is marked `status = "draft"`. The privacy policy was corrected on 6 Dec to match what the code does, and still needs a solicitor.
- **Audit-log retention period.** The audit log holds no emails or passwords, but nothing deletes old rows yet.

## Open questions

- **What the dashboard is for.** `/jobs/dashboard/` shows an applications pipeline (applied, in review, decision) that nothing in the site can fill, and the Save button that fed "saved roles" was removed because it never worked. Logins land on `/account/`, not the dashboard, until this is decided; the PRD puts the dashboard at `/account/`.
- **Which pages need login.** `PRD.md` §8.2 says Jobs, Companies and Salaries need login. The code keeps the sponsor search and companies public, which suits search traffic, and Salaries was removed.
- **Hero of the landing page.** The PRD specifies a drawn wordmark plus a 1184x600 "documentary still". The still is a placeholder office drawing and the wordmark repeats the masthead's, so the first real content starts two screens down.
- **`PRD.md` and `PLAN.md` disagree on scope.** The PRD added payments, CV Pack and part-time mode, which the first build brief excluded. `PLAN.md` has not been reconciled with it.
