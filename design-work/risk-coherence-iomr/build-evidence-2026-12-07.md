# Measured evidence for the isolated completeness slice

Recorded against `design/risk-coherence-iomr` after the owner comment on PR #9, comment 7489586944. This note does not approve the proposal, sign anything, or commit the model.

## Proposal

SCL pin `af21cc797dc93dc046f793e422248b99ee95f909`. Live model revision `1b7d7a28c7376b3a2204396efb3c50898f415455ca0b85435501856148030015`.

`proposal-6373a46a043314b2872c26d7` was updated through `update_proposal`. Previous revision `94baa5f42704ed40ea16ff2f6d41e15076c4334a4802c4453e53ec63e9e56125`. Revised revision `7e816b078cdafa99f99f31bb1e39fa45b046a77481c8d683b677af9a6ba1dcbb`. State `proposed`. Origin `ai-inferred`. Author claim `Grok`. No approval field. Validation status `valid`, findings empty, destructive changes empty. `get_intent_coverage` reports `candidate_valid` true.

OQ-001, OQ-002, OQ-003 and OQ-004 are `resolved` in the change list. OQ-005 stays `open`. Its context records that the first slice is accepted, and its Blocks value is `beyond-loopback-access`, which is not a record id. Network authentication and organisational authority were not chosen.

The change list marks the thirteen owner-accepted requirements `stated` and cites `design-work/risk-coherence-iomr/owner-acceptance-2026-12-07.md`. `requirement-sharing-is-not-completeness` and `requirement-disagreement-is-not-a-risk` stay inferred. Applying the proposal still rewrites every new record to basis `derived` and status `planned`, with `original_basis` `inferred`, because the origin is `ai-inferred`. SCL #90 tracks that rewrite. `product_ready` is false because the records are uncommitted. Canonical `validate_model` on the empty register is `valid`.

## Tests

```
cd /home/cello/ellensuly/backend && .venv/bin/python -m pytest -q --tb=line
29 passed in 0.67s
```

```
cd /home/cello/ellensuly/clients/ledger && node --test test/model.test.mjs
11 passed
```

`npm test` in the ledger package runs `node --test test/` and fails because Node treats that directory as a module. That script was already on the branch. The model file above is the suite that ran, including the check that a red completeness mark stays distinct from a high impact band.

## Limits

The new surface is one configured local principal and one synthetic scope, on the existing loopback API. Denied and absent callers get the same `404` body, `{"detail":"not_available"}`. The legacy API is unchanged. No network authentication, no production data, no deployment, and no engine winner.
