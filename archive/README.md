# Archive (labelled, not part of the analysis path)

These files are included only as historical lab records. They are not inputs
to `scripts/reproduce.sh` and are not needed to rebuild the paper.

## `superseded/`

- `RESULT.md` and `HANDCHECK.md` are the pre-amendment (phrase-match) records.
  They were superseded by the A7 hand-adjudication files
  `d1_generic_bw/RESULT_d1b.md` and `d1_generic_bw/ADJUDICATION_d1b.tsv`.
- `walk_log_run1_parserbug.tsv` is a superseded first walk log retained for
  provenance of a parser correction; `d1_generic_bw/walk_log.tsv` is the
  frozen walk used in the analysis.

## `scratch-views/`

- `view.py` and `view2.py` were print-only helpers used by the second coder
  to read blinded label groups. They are not part of the decision rule.
