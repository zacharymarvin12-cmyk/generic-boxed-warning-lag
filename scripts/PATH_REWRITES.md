# Path rewrites in this package

Frozen data files, `d1_generic_bw/decide.py` (sha256 prefix `e1d77125`),
`_lib/icc.py` (`6ad10ba9`), `_lib/stats.py`, the pre-registration, the
amendments, the critic reviews, and the first-coder results are
byte-identical to the laboratory copies. The laboratory source tree was
not edited.

A few scripts had absolute `/workspace/lab/...` paths. In this package
those paths are relative to the file or to the repository root, so a
clone runs offline without that directory layout. The changes are only
path and output-location rewrites: no analysis rule was changed.

| File | Change |
|---|---|
| `d1_generic_bw/analyze.py` | `sys.path` to `../_lib` (added `os`) |
| `d1_generic_bw/analyze_d1b.py` | same |
| `d1_generic_bw/stress.py` | same |
| `d1_generic_bw/wording_sens_d1b.py` | same |
| `d1_generic_bw/blind_f1/f1_agreement.py` | `D` from `__file__`; `sys.path` to `../../_lib` |
| `d1_generic_bw/blind_f1/critic_resolution/resolve_f1.py` | same |
| `d1_generic_bw/blind_f1/critic_resolution/resolve_f1_d1p.py` | same; writes `blind_f1/RESOLVED_REPLAY.md` instead of `/var/tmp/critic_d1f1/out.md` |
| `_lib/test_icc.py`, `_lib/test_stats.py` | `sys.path` to the `_lib` directory |
| `paper/check_numbers.py` | `LAB` is the repository root |
| `paper/build.sh` | uses `pandoc` / `tectonic` on `PATH`, with a fallback to a local offline kit if present |
| `paper/postprocess.py` | moves the public licence paragraph instead of the internal-draft banner |
| `paper/header-includes.tex` | running headers no longer say "INTERNAL DRAFT" |
| `paper/PAPER.md` | licence lines and internal-draft banner only (see the README) |

`decide.py` still has a comment naming the original `_lib` path; the
import itself was already relative and the file is unchanged.
`_lib/stats.py` keeps its original docstring. `_lib/test_icc.py` still
mentions a laboratory probe path in an optional test that returns early
if that file is absent.
