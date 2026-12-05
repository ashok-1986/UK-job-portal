# SOC data

`manage.py load_soc` loads these files. It rejects any mapping whose code is not in `occupations.csv`.

## occupations.csv: official

All 412 SOC 2020 unit groups, with the code and job type exactly as GOV.UK publishes them in
[Skilled Worker visa: eligible occupations and codes](https://www.gov.uk/government/publications/skilled-worker-visa-eligible-occupations/skilled-worker-visa-eligible-occupations-and-codes),
copied on 2026-12-06. GOV.UK changes that page when the immigration rules change; copy it again then.

## degree_map.csv and skill_map.csv: editorial, not reviewed

These link degree subjects and skills to occupations, each with a one-line reason. They were written in
commit 7bffbd4 without a cited source. They are not the adviser's data and have not been checked against
the adviser's shortlists, which is the Phase 1 gate in `PRD.md`.

That first version did not use SOC 2020 codes: only 32 of its 181 occupations had the right code and title.
On 2026-12-06 each row was moved to the official code whose title matches the title the row was written for.
For example, "Programmers and software development professionals" moved from 2133 to 2134. Rows whose
intended title has no exact SOC 2020 equivalent were taken out rather than guessed. They are kept in
`review/` with the title they were written for:

- `review/unresolved_degree_map.csv`: 37 rows
- `review/unresolved_skill_map.csv`: 145 rows

Most are SOC 2010 groups that SOC 2020 split or renamed, such as "Medical practitioners" or "Nurses".
Choosing the right new code for each one needs the adviser.

## Part-time list

`PART_TIME_FRIENDLY_SOCS` in `jobs/services.py` is also editorial and was re-coded the same way.
These intended titles had no exact SOC 2020 match and were dropped: Elementary administration occupations,
Pharmacy and other dispensing assistants, Collectors, sales representatives and agents, Merchandisers and
window dressers, Sales occupations n.e.c., Elementary cleaning, security, storage and construction
occupations, Elementary occupations n.e.c., Healthcare assistants, Nursery nurses and assistants,
Childminders and related occupations, Teaching and other educational professionals n.e.c., Tourist
information clerks, Personal service occupations n.e.c., and Cleaning and housekeeping occupations n.e.c.
