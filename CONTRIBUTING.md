# Contributing

Thanks for your interest. This is a small, focused tool; contributions
that keep it dependency-free and readable are very welcome.

## Ground rules

- **Standard library only.** No pip dependencies, ever. If a feature
  needs a third-party package, it probably belongs in a fork.
- **Indicators stay pure.** Functions in `indicators.py` take plain
  lists of floats and return numbers — no I/O, no globals.
- **Fail soft on optional data.** Anything beyond the spot mirror
  (funding, sentiment) must degrade to `None`/`null`, not crash.
- **Add a test.** New indicator math needs an offline unit test in
  `test_indicators.py` with a hand-checkable expected value.

## Workflow

1. Fork and create a branch.
2. Make the change; run `python3 -m unittest test_indicators -v`.
3. Run the CLI once against live data to sanity-check output.
4. Open a pull request describing the change and why.

Bug reports with the exact command and output are gold. Feature ideas
that fit the roadmap in the README are especially welcome.
