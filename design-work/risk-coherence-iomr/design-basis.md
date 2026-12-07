# Ellensúly — coherent contextual risk landscapes

## Authority and scope

7 December 2026. This is the design basis for the initial product IOMR asked for in gellsmore-svg/ellensuly#8. It preserves Ellensúly as an independently useful risk methodology. Abigail is a possible later consumer, not a required one, and this model does not name an Abigail record or a federation link.

The candidate was prepared against SCL development candidate `536abdd2a9bc4e43204615b1c3a22268dada039a`, experimental `iomr-evolved` 2.1.0. That pin is the one issue #8 names. SCL #75–#79 stay framework work. This repository has no second question register, so whole-model validation is not blocked by the register scan those issues describe. No newer SCL pin was required.

Main was inspected at `1cb2b3cc1cad4c31d830414859669614c532c4ca`. PR #6 (`iomr/consumer-root` at `c5e5d3771e8663266df4c060388c4ff73b99769e`) stays unmerged. Its `proposal-515d427cb7e1f416540f305e` is a 2.0.0 document-capture request of 19 `capture_source` operations, proposed and not approved, on a scaffold with no `model_id`. This branch does not copy those captures into the product graph, does not overwrite that proposal, and does not merge that PR. The captured bytes remain evidence that the existing documents were queued for a later governed copy.

No runtime change, deployment, model approval or network exposure is authorised here. The live API remains single-user. v1 limits in the README still apply.

## Overarching intent

Enable independent consumers to develop, inspect and evaluate coherent contextual risk landscapes, including the consequences and counter-risks of alternative responses, so that decisions can be informed without obscuring uncertainty or substituting an engine judgement for the decision-maker's judgement.

That sentence is the candidate root intent copied from issue #8. The refinements below are a decomposition for review, not a second purpose.

## Contextual decision graph

The graph is the primary analytical object. A canonical Risk is a reusable concept and does not carry a likelihood. A RiskExposure is that risk inside one decision context, with its own assessment. An Action is a first-class response, not a comment on an edge. A counter-risk is an exposure an action introduces, increases, exposes or otherwise makes relevant. The stored relation keeps a precise verb. A counter-risk is not a verdict that the action is wrong.

One exposure may be reached by several branches. One canonical risk may also appear as several exposures with different assessments. Those are different choices, and neither is collapsed into the other.

## Distinct assessment lenses

Likelihood, impact, proximity, velocity and confidence answer different questions. Proximity is not velocity. Confidence is not likelihood. Low confidence is not high probability. Where overall impact is omitted it is the maximum of the stated dimensions, not their average. Likelihood times impact is an ordinal prioritisation lens, and a higher product is not a ratio. Radar area, connectivity, convergence, cycles and centrality are not severity and are not combined into one score. Comparison of alternative actions reports the landscapes they open and does not name a winner. Summing ordinal scores along a branch is excluded. An action's landscape does not walk back out through the exposure that action answers.

## Owner-confirmed balancing decision

Owner clarification on issue #7, comment 7485546387, 7 December 2026:

One or more genuine balancing risks are an absolute minimum for a sufficiently understood contextual risk landscape. Recording an unbalanced risk is valid when it is explicitly incomplete, and it is never a compliant completed assessment. Never invent an edge or a risk to pass validation. A balancing graph may have many exposures, shared nodes and cycles. There is no forced one-to-one pairing and no numerical cancellation. Absence of understanding is itself an epistemic risk. Investigating it is a potential response with its own balancing exposures, such as capacity consumed, delay, or opportunity cost. The effort is an action. The uncertain adverse consequence is the risk. The epistemic risk and the cost of investigation do not establish that the original exposure's balancing requirement is satisfied. The original gap stays visible until a genuine contextual balancing relationship is grounded. Do not recursively create endless meta-risks or manufactured pairs. Structural completeness is distinct from evidence quality and severity.

## Genuine balancing completeness

Completeness is judged on the contextual landscape, not on the canonical risk abstracted from context. Zero genuine balancing exposures is a recorded, explicitly incomplete landscape. One genuine applicable balancing exposure can meet the minimum. Several exposures, a shared node or a cycle may be present and still leave a particular exposure incomplete. A self-link, a dummy pair or a number that cancels another number is not that minimum.

## Epistemic incompleteness

Insufficient understanding can be recorded as its own exposure beside the exposure whose balance is missing. An investigation is an action. Delay, consumed capacity and foregone opportunity are exposures that action can make relevant. Adding those records leaves the original gap incomplete. The engine does not mint a further risk merely because a gap remains.

## Candidate submission boundary

Issue #8 states the submission boundary to preserve. An authorised consumer may submit a candidate with traceable grounds, idempotency, contextual identity, and a tentative status until it is assessed. The engine does not invent probabilities. Access is checked before derivation and disclosure. A denial does not reveal whether a source or a destination exists. Identifying a possible exposure is not permission to publish an organisational risk or to carry out a treatment. Not every disagreement is a risk. The existing single-user runtime is not an organisational access model, and this tranche does not expose a network service or real organisational data.

## Existing distinctions

The distinctions this model preserves are already stated in `README.md`, `docs/domain-model.md` and `docs/risk-methodology.md` on main `1cb2b3c`: Risk is not RiskExposure; an Action is not an edge comment; proximity is not velocity; confidence is not likelihood; connectivity is not severity; convergence on one exposure is not reuse of one Risk as several exposures; a counter-risk is not "this action is wrong". The graph analysis reports structure and does not declare a winner. Those documents are the behaviour baseline. This design basis does not replace them.

## First learning slice

A synthetic decision, runnable without Abigail and without organisational data: delivery speed versus verification assurance.

Record a focal exposure for sacrificing verification in order to deliver faster. Then exercise:

- no identified balancing exposure, stored and reported incomplete
- one genuine balancing exposure, such as the delay or lost assurance that follows from keeping the verification
- several balancing exposures, a node shared with another branch, and a cycle, none of which completes an exposure that still lacks an applicable balance
- an epistemic exposure for inadequate understanding of whether the remaining checks matter, with the original exposure still incomplete
- an investigation action whose adverse consequence is delay or foregone work, which also leaves the original exposure incomplete
- a later genuine balancing relation that resolves the original gap without deleting the earlier incomplete state from history
- the same candidate submitted twice, yielding one identity, then revised grounds on that identity
- a denied submission that stores nothing and does not reveal whether the destination exists
- negative controls: a self-link, an invented likelihood, a disagreement with no exposure, a score or a cycle treated as completeness, and a landscape that walks back through the focal exposure

The rubric separates structural checks from a judge's agreement that a balance is genuine. No performance claim and no organisational access claim belong to this slice.

## Open questions for review

These stay open. The proposed model does not need them answered before it can be reviewed.

- Which responses and contexts make a balancing exposure applicable, and is that relation derived from alternative decision paths or stated explicitly?
- How should an epistemic exposure be represented so the original gap stays visible without automatic recursion?
- What grounds are the minimum for a balance to count as genuine?
- Who decides that further investigation is pertinent? Ellensúly can record the trade-off. Deciding to spend the effort is not claimed here.
- What access model has to exist before a candidate interface is reachable beyond the current loopback, single-user API?
