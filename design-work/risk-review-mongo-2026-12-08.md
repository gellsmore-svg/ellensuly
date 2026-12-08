# Independent balancing persistence verification

The active PR #9 branch was reconciled with main. The complete backend suite
passed 30 tests including the opt-in real MongoDB case, and the ledger suite
passed all 11 tests.

```sh
cd backend
ELLENSULY_TEST_MONGO_URI=mongodb://127.0.0.1:27017 python -m pytest -q
cd ..
npm --prefix clients/ledger test
```

Under the scoped API an explicit completeness recording and the addition of
one grounded balance produced a historical sequence of incomplete followed by
minimum met. Reopening with a fresh Mongo client retained those snapshots.
Replayed candidates kept their IDs and revised grounds stayed visible.
Denied and absent responses matched. The first test attempted to find a
history snapshot after an observational GET. The revised fixture explicitly
records the observation with POST before checking persisted history.

The existing behavioral suite also covered false and self-balances, adjacent
and cycling exposures, epistemic gaps, severity independence and the absence
of automatic choice. The legacy API remains inside its trusted host boundary.

Exact proposal revision
`7e816b078cdafa99f99f31bb1e39fa45b046a77481c8d683b677af9a6ba1dcbb`
validated on SCL main 43cc349 with zero findings. A submitted stated basis
remains a claim in AI-origin provenance. The nonlocal authority question and
formal approval remain open.
