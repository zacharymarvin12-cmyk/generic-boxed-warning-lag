# AN-D1F1 blind second coder log

- Mon Dec 7 9:57 AM ET: BLIND_INPUT_f1.tsv sha256 40e01b7287528c3b5510ad1b41b4eaf555a5cbbc4795b467d97847377e92a26e (46 rows x 10 cols; make_blind_input.py sha 1c8df674). Logged before any coding/reading of the contents.
- Mon Dec 7 9:59 AM ET: BLIND_RULINGS_f1.tsv sha256 9ed9f3eacc9ab801f330d37ac546aee925ccc4f5497b178556918c61f46e4d92 (46 rulings, rulings made from BLIND_INPUT_f1.tsv only; join to ADJUDICATION_d1b.tsv not yet done). view.py/view2.py = my reading helpers (print-only).
- Mon Dec 7 10:01 AM ET: joined to ADJUDICATION_d1b.tsv (step 4); F1_AGREEMENT.md sha256 27b8fd34d4648a2c83f098cc9caa40cf7c9250b87fcccac53ce9a30de6368f40, sidecar F1_AGREEMENT.md.sha256. Accidental pre-hash exposure: LOOPLOG/LESSONS lines showed pair-level aggregates only (pairs 246, G42/A37/U4, labeler LB 12.0%, event LB 9.0%, benzo 7.8%); no group-level rulings, notes or probes were seen before BLIND_RULINGS_f1.tsv was hashed.
