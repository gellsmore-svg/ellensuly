# Review candidates staged, 7 December 2026

Amendment of `proposal-6373a46a043314b2872c26d7` through `update_proposal`.
The clarifications from issue #8 comment 7488604398 are inferred candidates.
They are not owner decisions and they are not an approval.

## Service result

| | |
|---|---|
| Pin | SCL `43c0ba19fd7f52d96137dbcb00998533ba10b0fd` |
| State | `proposed`; reviewer approval required; approval absent |
| Proposal revision | `94baa5f42704ed40ea16ff2f6d41e15076c4334a4802c4453e53ec63e9e56125` |
| Previous revision | `a30082170196428adcf95240abfcdc46cb48b00ae534f836423d1c71e55e3e96` |
| Base model revision | `1b7d7a28c7376b3a2204396efb3c50898f415455ca0b85435501856148030015` |
| Validation | `valid`, 0 findings, no destructive changes |
| Whole model | `validate_model` valid |
| Changes | 117: 45 records, 65 relationships, 2 sources, 5 questions |
| Coverage | `get_intent_coverage` on the proposal: candidate valid, every intent traceable, no cycles. `product_ready` is false. |

`product_ready` is false because the records are uncommitted and because OQ-001 through OQ-005 are still open. That is intentional. The review did not include an owner acceptance.

The metamodel bytes are unchanged from `536abdd`. This check uses merged main so whole-model validation sees the register fix.

## What changed

The only `stated` record in the change list is `decision-genuine-balancing-minimum`.

`intent-coherent-risk-landscape` and `decision-candidate-is-not-authority` are now `inferred`. The root sentence remains the issue #8 candidate wording. The submission decision remains the distillation of the issue's task bullets.

Staged on existing inferred requirements, and still open in the questions:

- A genuine balance is a contextual adverse exposure of a plausible response, alternative or inaction, with grounds and a rationale. Adjacency, an equal-and-opposite pair and a severity comparison do not qualify. An action-mediated consequence is preferred where that path exists. No new edge type.
- The incomplete mark is red, and red is not a severity. A later genuine balance leaves the earlier incomplete result readable.
- The decision to investigate belongs to the decision-maker or an authorised consumer. The engine records the trade-off.
- Authority and a non-disclosing denial apply to landscape reads, comparisons, completeness, epistemic records and submission. The first fixture uses one configured local principal and a synthetic scope. Network authentication stays outside it.

`requirement-fixture-local-principal` is the new inferred requirement. PR #6 is untouched: `proposal-515d427cb7e1f416540f305e` is still a proposed 19-operation capture on `iomr/consumer-root` at `c5e5d37`.

## Basis on commit

The proposal origin is still `ai-inferred`. Applying it would store new records as `basis: derived` with `original_basis: inferred`. The change list is where `stated` and `inferred` stay distinct.

## Not done

No approval, no canonical write, no runtime fixture, no merge of PR #6 or PR #9.
