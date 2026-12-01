# Contributing

Ran a kit? Open an issue titled with the kit name and your machine (for example `exact-vector-search on RTX 4090`),
and attach:

- the `errors.csv` the kit wrote,
- your CPU or GPU model, operating system, and the library versions `run.sh` printed.

If your exact hash differs from `EXPECTED.md`, that is a bug we want to hear about; please say so in the title.
If a float hash differs, that is the precision drift the kit is designed to show.

Pull requests that add a baseline library (at its fastest setting) are welcome. Scripts are Apache-2.0.
