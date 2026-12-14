# ORCIRA Core investigations

Start with the [catalog](catalog.json). Each 2.0.0 bundle contains a complete, fictional investigation using the existing Core record binding. Read the bundle alone or use its matching optional layer file. [Earlier composed records](../v1/README.md) keep their original identifiers, decisions, policies and hashes.

## What stays in Core

Core contains every investigative question, evidence requirement, answer, selected route, revision and handoff. Questions about the existence of an approval or a response plan are factual. An approval requirement belongs to the organization. A plan alone establishes neither authorization nor execution. Missing or incomplete evidence can leave a question unknown.

The public graph and profiles are shared across cases. Each example explicitly identifies direct reuse, related questions and case-specific evidence tests. These examples do not add routes to the 609-question public graph.

## Optional layers

A layer file pins the exact Core definition by identifier, version and SHA-256. Each annotation names an existing question. Vendor annotations describe collection or tool support. Business annotations describe local review and authority. Either, both or neither can be shown. Annotations cannot define a question, select a route, supply evidence, change an answer or authorize an action. Actual observations, approvals and actions require their own attributed records.

Run the Core validator on the bundle first. Then use checkComposition in composition.mjs to check reachability and validate any optional annotations. An invalid layer can be discarded independently. The same subject, interval and occurrence remain selected when a layer is hidden.

Run node examples/investigations/v2/build.mjs to regenerate the five examples, then node scripts/build_dataset.mjs to refresh the public inventory. Run npm run check to verify both versions.
