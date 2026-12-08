# Initial product IOMR: modelling review

Model bootstrap, validation and a reuse assessment only.
Nothing here approves the model, changes the runtime, merges PR #6, or
authorises a network service. Main `1cb2b3c` and the unmerged consumer-root
branch stay as they are.

## Tooling

SCL development candidate `536abdd2a9bc4e43204615b1c3a22268dada039a`,
experimental `iomr-evolved` 2.1.0. The service ran from that tree against
this repository. Issue #8 names this pin. A newer pin was not required:
this repository has no second question register, and SCL #75–#79 were left
as framework work.

## Bootstrap

SCL still has no bootstrap operation (SCL #75). The scaffold is
configuration:

- `imk.json`: `iomr-evolved` 2.1.0, model path `knowledge`, `model_id`
  `ellensuly`.
- `knowledge/metamodel.json`: the shipped 2.1.0 metamodel at `536abdd`.
- `knowledge/nodes/records.json` and `knowledge/relationships/links.json`:
  empty arrays. No canonical record was written directly.
- `meta/open-questions.md`: the register header only. The five questions
  are in the proposal and compile on commit.

`get_context` reports model `ellensuly` at revision
`1b7d7a28c7376b3a2204396efb3c50898f415455ca0b85435501856148030015`.
`validate_model` on the empty scaffold is valid.

## Reconciliation with PR #6

PR #6 remains open and unmerged at `c5e5d37`. Its scaffold is 2.0.0, path
`meta/iomr-model`, with no `model_id`. `proposal-515d427cb7e1f416540f305e`
holds 19 `capture_source` operations for the documents and bundles then on
that branch. It is still proposed. This branch does not contain that file,
does not recapture those bytes, and does not treat the capture list as the
product meaning. The new model is a separate candidate. A later integration
can still commit the document captures into a governed source set; that is
not this tranche.

## Proposal

| | |
|---|---|
| Proposal | `proposal-6373a46a043314b2872c26d7` |
| State | `proposed`; one reviewer approval required; approval absent |
| Origin | `ai-inferred`; author claim `Grok` |
| Proposal revision | `a30082170196428adcf95240abfcdc46cb48b00ae534f836423d1c71e55e3e96` |
| Base model revision | `1b7d7a28c7376b3a2204396efb3c50898f415455ca0b85435501856148030015` |
| Validation | `valid`, 0 findings |
| Changes | 106: 44 records, 56 relationships, 1 source, 5 questions |
| Destructive changes | none |

The change list keeps three records at basis `stated`:

- `intent-coherent-risk-landscape`, the root sentence from issue #8
- `decision-genuine-balancing-minimum`, from issue #7 comment 7485546387
- `decision-candidate-is-not-authority`, from the submission boundary in issue #8

Nine requirements are `derived` from the existing domain model and risk
methodology. Fourteen requirements, five refinements, five outcomes, five
interactions, the actor and both systems are `inferred`. Each inferred
record carries its own inference. Preview applies an `ai-inferred` proposal
by recording `original_basis` as `inferred` and storing `basis` `derived`.
That preview rewrite does not change the basis written in the change list.
It is not a human statement, and it is not approval.

## Traceability

`get_intent_coverage` on this SCL pin reads the committed model only
(SCL #77). Coverage below was computed in memory with `apply_changes` and
`intent_coverage`, which write nothing.

| Intent | Coverage | Uncovered leaves | Untraced outcomes | product_ready |
|---|---|---|---|---|
| intent-coherent-risk-landscape | descendant | none | none | true |
| intent-contextual-decision-graph | direct | none | none | true |
| intent-distinct-assessment-lenses | direct | none | none | true |
| intent-genuine-balancing-completeness | direct | none | none | true |
| intent-epistemic-incompleteness | direct | none | none | true |
| intent-authorised-candidate-submission | direct | none | none | true |

No refinement cycle. Every outcome has a model, and every model has at
least one requirement. `product_ready` here is coverage readiness only.
SCL #78: that flag does not see open questions or proposed status. The
High questions below still block treating the landscape rules as settled.
A valid graph is not evidence that a balance is genuine or that the
runtime behaves this way.

## Open questions

| ID | Risk | Blocks | Question |
|---|---|---|---|
| OQ-001 | High | requirement-at-least-one-genuine-balance | Which responses and contexts make a balance applicable, and is the relation derived from decision paths or stated explicitly? |
| OQ-002 | High | requirement-no-automatic-meta-risks | How is an epistemic exposure stored so the original gap stays visible without recursive meta-risks? |
| OQ-003 | High | requirement-no-manufactured-balance | What grounds are the minimum for a balance to count as genuine? |
| OQ-004 | Medium | requirement-investigation-cost-is-a-consequence | Who decides that further investigation is pertinent? The model only records the trade-off. |
| OQ-005 | Medium | requirement-denial-discloses-nothing | What access model is required before a candidate interface leaves the loopback, single-user API? |

## Reuse of the current implementation

Backend tests on this branch, which matches main `1cb2b3c`: 26 passed
(0.33s). Frontend and ledger tests were not run. Classification is against
the candidate requirements. Existence is not conformance to the new
completeness rules.

Retain, with tests already covering the behaviour:

- Canonical risk carries no likelihood; exposures do. Distinct objects and APIs.
- An action is its own object, with category and decision status.
- Directed effect verbs and the resulting-risk workflow. A counter-risk is not a verdict.
- Shared exposure and repeated canonical risk stay distinct (`test_convergence_on_shared_exposure`, `test_repeated_canonical_risk_is_not_collapsed`).
- Confidence is not likelihood; the score is an ordinal product with a caveat; uncertainty is the explicit reverse of confidence; omitted overall impact is the maximum dimension.
- Comparison does not rank a winner (`test_compare_actions_does_not_rank`).
- Reachability, cycles and centrality are structural. An action landscape does not walk back through the exposure it answers (`test_reach_does_not_walk_back_through_the_decided_risk`, `test_decision_branch_keeps_its_root_but_not_sibling_branches`).

Adapt, once the open questions have an answer:

- Exposure `status` is a free string and defaults to `open`. It does not record balancing completeness, and it must not be overloaded with likelihood or severity.
- Landscape comparison does not report a completeness result beside the landscape.
- Effect verbs can show that an action makes another exposure relevant. Whether that path is already a balancing relation is OQ-001. No new edge type is proposed.

Create, for the first slice. None of these exist in the API or the tests:

- An explicit incomplete result for zero genuine balances, and a refusal to treat a self-link, a dummy pair, a cycle or a score as that balance.
- An epistemic exposure that leaves the original gap incomplete, and no automatic further meta-risk.
- One candidate identity, revision of grounds, no invented likelihood, tentative until a decision-maker assesses it, and a denial that does not reveal whether the destination exists.
- The delivery-speed fixture. The seeded graph is supplier continuity, which remains useful comparative evidence.

Unknown until the questions are answered:

- The minimum grounds that make a balance genuine (the exposure already has an evidence string; that string is not a threshold).
- Any organisational authority beyond loopback binding and the optional non-loopback token (`test_bind`). That control is not the candidate-denial rule.

## Bounded experiment

Specified in `design-basis.md` under "First learning slice". It is a
synthetic delivery-speed versus verification-assurance graph, run locally,
with the cases above and the negative controls. It does not call Abigail,
does not use organisational data, and does not open a network service.
Structural checks are separate from a judge's agreement that a balance is
genuine.

## Not done

The proposal is not approved and not committed into the canonical model.
No runtime file was edited. PR #6 was not merged. Issues #7 and #8 stay
open. The next step is owner review of the root intent, the two stated
decisions, the inferred requirements, and OQ-001 through OQ-005.
