# PREREG_B6_D1 AMENDMENTS (append-only)
Governs frozen prereg PREREG_B6_D1_GENERIC_BW_20261206.md sha256 1ce90091133606d88850331a683cfe95b9c3ad8ae04a01762ffb6e0cfb29ceee (rule at its line 8). Entries are timestamped ET; A1-A4 copied verbatim from Critic CR_B6D1_AMEND_20261206.md (0cbe31ab). Hashed before any frame draw; NOT run.
Note 2026-12-06 20:32 ET: A1-A4 were first appended inside the prereg (sha 6531fd34, kept as PREREG_B6_D1_GENERIC_BW_20261206_inplace_6531fd34.md). Moved here to honor line 8; the prereg was restored byte-identical to 1ce90091.

## AMENDMENTS (append-only; text above this heading is frozen at 1ce90091; kept as PREREG_B6_D1_GENERIC_BW_20261206_v1.md)
Amendment 1, Sun Dec 6 2026, 8:32 PM ET. Source: Critic ruling `scouting/CR_B6D1_AMEND_20261206.md`, sha256 0cbe31ab1c0199fbd981f659427b677b9a264bed5744792861afaba5d219650a, verified before paste. A1-A4 are pasted below verbatim. Where they conflict with the frozen text above, A1-A4 govern. They were hashed before the frame draw, and the prereg has NOT been run. Trigger: `scouting/B6_D1_ARCHIVE_PROBE_20261206.md` (daca224f).

> A1. Negative control: the phrase is absent from the Boxed Warning section (LOINC 34066-1) of the pre-change reference version, or that version has no such section. Reference version: the RLD's last SPL version published before the change approval date. If none exists on DailyMed (for example, the setid was replaced), use the latest pre-change archived version of any ANDA SPL for the same drug, and log which source was used.
> A2. Exposure match (replaces "searched over the full SPL JSON"): a current ANDA SPL is exposed if the phrase is absent from its Boxed Warning section (openFDA `boxed_warning`, or LOINC 34066-1 when the field is missing). Every exposed pair whose phrase appears in a non-BW field is hand-checked against the label's own headings. The full-SPL match is reported as a non-gating sensitivity.
> A3. The uniqueness control is no longer a gate (A2 makes it redundant). Report it only.

> A4. If more than 1/3 of walked events are replaced as "neg-control unavailable" after both A1 sources are tried, the result is INCONCLUSIVE (frame), never KILL or GO. The walk log reports, for each replaced event, its reason and whether the RLD setid starts after the change date.

Disclosure (Sun Dec 6 2026, 8:32 PM ET): the excluded montelukast peek was already disclosed. In it, 2/68 SPLs (AvPAK, AvKARE) contain the phrase but have no openFDA `boxed_warning` field. Under A2 they would go to the A2 hand check. Montelukast remains EXCLUDED from the frame. This disclosure changes nothing in the counts, and no outcome has been counted for any frame drug.
