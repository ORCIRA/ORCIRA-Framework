# What should TENSOR standardize?

**Cyber investigations only · Research note · December 13, 2026**

A team receives a case from an outside responder. An agent found evidence of a cloud change. A human left the policy question open. The team has a different case system. Can it see what was checked, challenge the finding, and finish the review without starting over?

**Recommendation. Give analysts one useful, reusable procedure on day one. Standardize the record that lets another person or tool pick up the work.** Keep the public investigative questions versioned. Let vendors explain how their evidence meets those questions and let organizations set their own obligations. Require the case to identify which versions actually applied.

Several established projects already address major parts of this. The strongest alternative to a new standard is an HCIP playbook, a CASE/UCO investigation record, CACAO execution reports and a few shared conventions. TENSOR should specify and test those conventions first. Whether they require another permanent file format is still open.

[Technical experiment and reproduction](experiment.md) · [Results and question review groups](results.json) · [TENSOR validation controls](controls.json) · [Existing draft charter](../../../proposals/founding-core-v0.1.0/00-charter.md)

## Three findings that change the plan

1. **A valid exchange can preserve the wrong relationship.** In a local experiment across seven synthetic cases, the CASE validator accepted a graph with two follow up questions assigned to the wrong routes. Both destinations still existed. The TENSOR candidate caught that swap in its own cloud case. There is value in checking the meaning of a route against the exact procedure that produced it. A CASE profile could enforce that same rule.
2. **A valid TENSOR record can contain a poor explanation.** The candidate accepted a rationale replaced with “Looks right to me.” in an isolated record. Supplying the original exposed the edit. Reviewers still have to judge whether the explanation supports the conclusion. History, structural checks and professional judgment do different jobs.
3. **The catalog is harder to navigate than its size suggests.** The working graph has 609 question IDs, 200 distinct prompt texts and 56 groups worth checking for duplication. One useful procedure a team can adopt is a better opening offer than a count of questions.

These findings come from local tests, described in [the experiment](experiment.md). They establish neither independent interoperability nor time saved by practitioners.

## What John's writing commits the project to

I located two direct TENSOR articles in the [public writing archive](https://johnsu.io/writing/). The surrounding essays add important design constraints. The final column is my interpretation for the current draft. The essays reflect their publication dates.

| Article | Original argument | Implication for TENSOR |
| --- | --- | --- |
| [Hello and let's K.I.S.S.](https://johnsu.io/writing/hello-lets-kiss/) · October 2018 | Large SOPs age as tools change. Small linked procedures help people remember what matters while leaving room for judgment. | Put the next useful question and its purpose in front of the analyst. Let the system capture identifiers, time and versions. Keep tool instructions separately maintainable. |
| [Unpacking the TENSOR Core Schema](https://johnsu.io/writing/tensor-core-schema/) · May 2025 | Give reusable questions and branches predictable identities, seven domains, priorities and room for extensions. | Keep identifiers and explicit versions. The article's example weights and naming rules describe an early draft. Today's graph and individual case records have different identities. Let local impact and policy determine urgency unless a shared scale is validated. |
| [The Quiet Crisis of AI Transparency](https://johnsu.io/writing/quiet-crisis-ai-transparency/) · July 2025 | Make consequential automated choices accountable through connected records and human oversight. | Preserve the accountable actor, relevant evidence references, decision basis, authority, result and review. Limit access to sensitive inputs. An agent's retrospective explanation alone cannot establish what evidence it used. |
| [Against the Black Box](https://johnsu.io/writing/against-the-black-box/) · August 2025 | Define the important decision points in advance. Measure explanation time, ability to repeat the work, coverage and variation. | Distinguish the allowed paths from the path actually taken. Measure departures and their reasons. Two informed reviewers may disagree. Test whether each can reconstruct the other's basis. |
| [The Quiet War for Position and Time](https://johnsu.io/writing/quiet-war-position-time/) · August 2025 | Apparently independent observations may depend on the same underlying reference. | For a cyber timeline, distinguish event time, collection coverage and record time. Three copies from one source can still share the same gap. |
| [The Brutality of Perspective](https://johnsu.io/writing/brutality-of-perspective/) · September 2025 | Roles, assumptions and pressure change how people interpret the same facts. | Retain dissent and alternatives. A security analyst, control owner and executive can make different judgments about one observation without rewriting it. |
| [Going Beyond D3FEND](https://johnsu.io/writing/tensor-beyond-d3fend/) · November 2025 | Investigations move across domains. Organizations should be able to add their own actions and invite another responder into a case. | Make the outside responder the acceptance test. Separate a technical finding, its vendor evidence and the company's decision. A link to another question grants no authority and supplies no answer. |
| [One MCP Gateway, One Giant Tool List](https://johnsu.io/writing/mcp-gateway-tool-hierarchy/) · August 2026 | Preserve useful context across systems and test what ordinary and extension aware clients can understand. | Show which organization and tool supplied each answer. Allow a basic reader to inspect the history. Require it to flag any missing semantics that affect a conclusion. |

### How to reconcile the two strongest ideas

The 2018 SOP argument values flexibility. The 2025 decision graph argument values a predetermined method. Both work if the published method says what a defensible answer requires and which decisions need authority. Analysts can choose the order of independent questions, record an exception or keep a question open. A reproducible method gives the next reviewer a way to examine those choices.

Use three distinct claims. **Reconstruct** the original path from the record. **Reassess** the same question against the same available evidence and rules. **Repeat collection** only when the data and permissions still exist. An expired source can leave the first possible and the others impossible. Rerunning an AI model may also produce a different answer. Preserve the original assessment and explain material differences.

### What to update before citing the articles in a standards proposal

* Describe the consortium as the current project identity. The [stewardship record](../../stewardship.md) documents one founder holding the initial roles and an unresolved independence problem for appeals. An independent body has yet to ratify the candidate.
* Date the early schema examples. The [dataset](../../../dataset/current.json) separates graph, graph schema and record binding versions. The [candidate contract](../../../core/v0.1.0-draft.1/binding.md) separates a question definition from each subject and time specific instance. The original description of a central schema is historical.
* Qualify claims of universal compatibility, consistent conclusions and reduced effort. They are testable goals. The seven domains organize entry points. They do not establish coverage of every event or guarantee a unique path.
* Preserve the originals and add an editorial note if republishing. The 2025 AI essay's midyear full application date is outdated. The [European Commission timeline](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) is phased and [Article 12](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-12) concerns logging for high risk systems. The [SEC summary](https://www.sec.gov/newsroom/press-releases/2023-139) generally ties the four business day disclosure period to a registrant's materiality determination. Neither source prescribes TENSOR or a particular graph. Keep broader legal claims out of the adoption pitch pending a separate review.

## Where the closest alternatives overlap

### HCIP gives an analyst a usable starting point

Chris Sanders' [Human-Centered Investigation Playbooks 1.1](https://chrissanders.org/hcip/Human-Centered%20Playbook%20Standard%20v1.1.pdf#page=4) treats a cue as the reason to open a playbook. Its standalone forms organize guidance around an artifact, technique, phase or malware family. A separate form connects a playbook to a detection. A question can include context, candidate sources, a relative time range and optional technology specific queries. Related playbooks give the analyst room to follow the evidence. [Sanders explains the design](https://chrissanders.org/2025/06/human-centered-playbooks/) in terms of analyst cognition.

**Where it wins.** It is simple enough to write and useful before a second tool adopts it. [Security Onion 2.4.160](https://blog.securityonion.net/2025/06/security-onion-24160-now-available.html?m=0) shipped Guided Analysis and reported generated content covering about 58,000 rules. Its release linked HCIP 1.0. This is evidence of implementation and content reach. It does not measure deployments, use, effectiveness or exact 1.1 coverage. Current documentation shows [guidance inside alerts](https://docs.securityonion.net/en/3/main/alerts/), [content quality caveats](https://docs.securityonion.net/en/3/main/detections/) and separate [case history](https://docs.securityonion.net/en/3/main/cases/).

**What to reuse.** Offer authors an HCIP view of a procedure. Retain the source document and version. Map a prompt to a candidate question, context to explanatory guidance and possible sources to suggestions. A suggested source cannot count as evidence inspected. Anchor a relative range to the actual case event and preserve clock uncertainty. The published standalone field description suggests a positive integer playbook ID while examples use UUIDs. Preserve source IDs verbatim and record the producer convention. Check redistribution rights for contributed content independently of the standard's CC BY 4.0 notice.

**Where TENSOR can help.** HCIP's question list describes how to guide an investigation. I found no portable completed assessment in those question fields that requires the selected evidence, subject, answer criteria, revision and role of each input. Never join by question text or list position. Give the author a review step to bind the external question to an exact TENSOR version. Exporting a guide alone loses the case history.

### CASE/UCO is the strongest alternative to a new case format

[CASE](https://caseontology.org/resources/case_design_document.html) extends UCO to represent investigative work. Investigations group related objects. Investigative actions can identify performers, objects and results. Provenance records connect actions and resulting material. Assertions and analytic results can describe interpretations. [The project's FAQ](https://caseontology.org/resources/faq.html) explicitly contemplates mapping existing tools to a shared representation.

[Release 1.5.0](https://caseontology.org/releases/1.5.0/) incorporates UCO 1.5.0, including a way to specialize action classes as techniques. **One correction to the earlier comparison matters.** The design discusses evaluating hypotheses. The specific Hypothesis and EvidenceEvaluationResult concepts were [announced for comment](https://groups.google.com/a/dfrws.org/g/dfsci/c/cwxJXNxIpls) and [issue 190](https://github.com/casework/CASE/issues/190) describes proposed semantics. The tested release lacks those dedicated classes. An analyst's confidence in a conclusion and the probability of seeing evidence under competing explanations are different quantities. Do not silently convert one into the other.

**Adoption evidence.** The [CASE adopter list](https://caseontology.org/community/adopters.html) includes Autopsy and NetworkMiner among tools reading or generating CASE. [Incident response examples](https://caseontology.org/examples/incident_response/) illustrate provenance. A product listing does not prove two products exchange all fields, support the same version or enforce a TENSOR decision rule.

**Design decision.** Start with a profile, meaning an agreed way to use existing CASE properties, plus explicit validation rules. Our limited projection preserved selected facts with CASE relationships and locally agreed labels. A receiver needs the label definitions. If generic relationships make key concepts difficult to validate or query, test a small typed extension for question instances, input roles and selected routes. Keep the existing JSON candidate as a reference for comparison. Require evidence of a material loss or cost before making a separate format permanent. [Experiment details](experiment.md)

### CACAO already covers human and automated investigation workflows

[OASIS CACAO 2.0, Committee Specification 01](https://docs.oasis-open.org/cacao/security-playbooks/v2.0/cs01/security-playbooks-v2.0-cs01.html) explicitly includes investigation playbooks. Sections 3 to 5 cover workflow metadata, steps, branching, parallel work and manual commands. A switch can route an explicit outcome. Ordinary step success and failure describe execution. A successful task can establish that the evidence is incomplete.

[Open Cybersecurity Alliance's CACAO Roaster](https://github.com/opencybersecurityalliance/cacao-roaster) documents authoring, validation and integration with TNO's SOARCA. [SOARCA's Reporter](https://cossas.github.io/SOARCA/docs/core-components/reporting/) can send execution details, output variables and step results to other systems. These capabilities overlap directly with the automation audit story.

**What to link.** Keep the playbook ID and revision, step ID, particular run, actor, result reference and execution status. Keep the relevant question instance, evidence and interpretation alongside them. A manual task can be assigned but never completed. A completed action can fail its intended purpose. A company policy can still require an independent approval. A recipient must apply its own authority rules.

**Decision.** Avoid a new workflow engine. Test a report from a completed task with incomplete evidence, a pending manual review and two branches finishing in reverse order. Preserve the distinction between a proposed action, authorization, attempt, reported completion and independently checked effect. This study reviewed the specifications and reporting documentation. It did not run an orchestration platform.

## What the established frameworks teach us

### MITRE ATT&CK and D3FEND

[ATT&CK](https://www.mitre.org/news-insights/publication/mitre-attck-design-and-philosophy) has the clearest evidence here of broad use across security disciplines. The [2026 IEEE recognition](https://www.mitre.org/news-insights/award/mitre-attck-recognized-ieee-computer-society-cybersecurity-award-practice) specifically cites operational impact and adoption. [Version history](https://attack.mitre.org/resources/versions/) and [structured distribution](https://attack.mitre.org/resources/attack-data-and-tools/) let implementers reference a stable release and update independently. [Detection strategies](https://attack.mitre.org/detectionstrategies/) already connect technique level concepts with platform specific analytics. TENSOR should adopt the discipline of addressable objects, citations, version history and multiple ways to consume the same content.

[D3FEND](https://d3fend.mitre.org/about/) models defensive techniques, artifacts and relationships. [Its tools](https://d3fend.mitre.org/resources/) support inference and graph construction. The 2025 article's analogy of defensive nouns and investigative verbs is memorable but technically incomplete. D3FEND already models actions. The stronger distinction is between a documented capability and the evidence that justified a particular judgment.

In the cloud example, a defensive technique can suggest what evidence might exist. A reviewer still needs the actual source, coverage and subject. Make MITRE references optional and versioned. A benign administrative change can merit investigation without any attribution to an adversary technique.

### NIST and CISA through a government buyer's eyes

[NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) is an incident response profile for CSF 2.0. It recognizes [playbooks as one form of procedure](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-61r3.pdf#page=17). [RS.AN-06 and RS.AN-07](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-61r3.pdf#page=37) distinguish investigative records from the incident data and metadata behind them. Both need integrity and provenance. The accompanying guidance also covers confidentiality and authorized access. [CISA's federal playbooks](https://www.cisa.gov/sites/default/files/2024-08/Federal_Government_Cybersecurity_Incident_and_Vulnerability_Response_Playbooks_508C.pdf#page=3) provide procedures for defined federal civilian use. Agencies already have procedures, authorities and reporting obligations to preserve.

A program officer could request the following demonstration in a pilot.

| Acceptance question | What a credible demonstration would show |
| --- | --- |
| Can we reuse existing procedures? | Map one approved SOP into a small set of shared and local questions. Retain its owner, revision and any unmapped requirement. |
| Can we review the investigation after the supplier leaves? | Read an exported record in a separately authored tool. Resolve the procedure version offline or explicitly report the gap. Show who did what and which evidence was inaccessible. |
| What establishes integrity? | Distinguish a matching definition digest from trustworthy authorship, verified source evidence, protected record history and custody. Demonstrate those controls in the receiving environment. |
| Can an outside reviewer see less? | Withhold one source. Disclose the missing material and its effect without leaking restricted information in the description. Test whether the reviewer correctly limits the conclusion. |
| Who was authorized to decide? | Preserve the claimed authority, policy version and actual review. The receiving agency independently verifies authority before taking any action. |
| Can we challenge the record? | Enter a disagreement or correction. Keep the earlier decision, mark dependent conclusions for review and identify who resolves the dispute. |

A passing validator is one exhibit in that demonstration. Procurement, custody, access, retention and integrity controls require separate evidence. This study establishes no government approval, conformance or admissibility.

### Other work worth borrowing

| Source | Existing contribution | Specific boundary to preserve |
| --- | --- | --- |
| [Sigma rules specification](https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html) | Reusable content with IDs, lifecycle status and relationships to earlier rules. | Publish maintained questions with authors, successor links, examples and deprecation guidance. An alert points to a potential investigation. |
| [MITRE ATLAS](https://atlas.mitre.org/) | Knowledge of threats involving AI and documented examples. | An AI system under investigation and the assistant performing an assessment have separate roles. |
| [OCSF Incident Finding](https://github.com/ocsf/ocsf-schema/blob/main/events/findings/incident_finding.json) and [Detection Finding](https://github.com/ocsf/ocsf-schema/blob/main/events/findings/detection_finding.json) | Normalized events, findings, incident status, verdicts and evidence fields. | Preserve upstream IDs, transformations and scope. A vendor verdict is an attributed input. Export quality and collection completeness are separate questions. |
| [STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html) and [TAXII 2.1](https://docs.oasis-open.org/cti/taxii/v2.1/os/taxii-v2.1-os.html) | STIX conveys intelligence, sightings and opinions about other objects. TAXII supports exchange through collections. | Preserve object identity and markings. An opinion about intelligence has different semantics from a question assessment bound to a subject and interval. Label a partial export. |
| [Attack Flow](https://center-for-threat-informed-defense.github.io/attack-flow/language/) | A STIX extension for adversary action sequences and conditions. | Reference the suspected sequence separately from the path the investigator took to establish it. |
| [VERIS](https://verisframework.org/) and [FIRST CSIRT Services Framework](https://www.first.org/standards/frameworks/csirts/csirt_services_framework_v2.1) | Consistent incident description and an inventory of response services and functions respectively. | Use the former for downstream incident characterization and the latter for responsibility mapping. Neither determines whether the available evidence suffices for a particular answer. |
| [ICD 203 analytic standards](https://archive.dni.gov/files/documents/ICD/ICD-203.pdf#page=5) | An intelligence community precedent for explaining assumptions, uncertainty, alternatives and judgments. | Borrow review questions about competing explanations. Do not imply the directive governs every cyber team. |

### The competitor inside the customer's existing tool

[Elastic](https://www.elastic.co/docs/solutions/security/detect-and-alert/write-investigation-guides) attaches Markdown investigation guides to rules. [Microsoft Defender](https://learn.microsoft.com/en-us/defender-xdr/phishing-triage-agent) documents agent verdicts with evidence and natural language rationale. Security Onion combines guidance with case history. SOARCA can report workflow execution externally. A team may reasonably ask what value another standard adds.

Test the difficult moment when a customer switches vendors, calls in outside help or asks a reviewer to revisit an older decision. An independent recipient should be able to say which finding remains supported, which decision now needs review and why. If the customer's current export does that faster with equal fidelity, TENSOR has more work to do.

## The first procedure I would put in front of a team

**Does this cloud change need review?** Use the existing [fictional cloud record](../../../examples/investigations/v1/cloud-review.bundle.json) and its [definition](../../../examples/investigations/v1/cloud-review.definition.json). Here is the entire first view I would test.

| Question shown to the analyst | Answer in the record | Why it matters |
| --- | --- | --- |
| Does the tenant audit record show this settings change on the archive bucket during the review window? | **Yes.** The agent found the matching operation at 08:42 UTC. | The public question Q4 is about a matching record. It does not decide authorization or business impact. |
| Does the export document its source and coverage? | **Yes.** The agent cited receipt 17. The export lists a gap after 08:50 UTC. | Vendor question Q9001 concerns the quality of the disclosure. Coverage is incomplete even though this check passes. |
| Does company policy require review? | **Unknown.** The analyst could not verify whether the bucket was a production resource. | Company question Q9002 depends on the scope of policy 1.0. The missing classification belongs with the policy question. |

**Handoff.** The change is documented. The later gap limits what can be said about subsequent activity. Ask the resource owner for the classification that applied at the time. If it arrives, append the new assessment and check which decisions it affects.

The public question opens two independent checks. Either check can finish first. The company rule belongs to the organization. A procurement team or a vendor could apply different escalation rules on top of the same technical finding. The example's public graph is `0.20261016a`, both local layers are `1.1`, the policy is `1.0`, the composed definition is `1.4.0` and the binding is `0.1.0-draft.1`. Software should retain these distinctions without asking the analyst to enter five version strings.

For the public library, publish a short title, cue, purpose, scoped question, evidence expectations, three answer conditions, common misunderstanding, open issue and worked handoff. Keep the exact predicates available for audit. When rendering friendlier text, test two traps in particular.

* “Does the export disclose its gaps?” and “Is the export complete?” can have opposite answers on the same evidence.
* “No matching record in the examined material” does not establish that the event never happened. “Unknown” must survive when the search could not be completed.

The public library can be open while case evidence and organization policy remain private. Publish synthetic examples and redistribution terms. Let a team use one procedure in its existing tool and export the completed record when needed.

### The companion case for an AI governance team

The [charter](../../../proposals/founding-core-v0.1.0/00-charter.md) names teams governing agents as the first adoption community. The cloud case shows an agent helping a human. [Case A](../../../core/v0.1.0-draft.1/examples/case-a.record.json) reverses the roles. A human investigates an agent job. The record supports a transfer, the content assessment is initially unknown, and the incident lead chooses a precaution. Later evidence changes the content finding. The original precaution must still be judged against what was known when it was chosen.

Give a reviewer the case before and after that revision. Ask whether the agent's action, the investigator's conclusion and the organization's authorization are separately attributable. An export showing only the final answer would make an earlier decision look better informed than it was. That is a specific, measurable audit failure a vendor can test.

## How to decide whether this deserves adoption

**For practitioners.** Compare a short playbook with the team's current SOP on matched synthetic cases. Use the same source material, time allowance and policy. Alternate which method comes first. Record authoring and update effort as well as analyst time. Repeat after a tool change to test the original promise of SOP reuse.

**For vendors.** Ask a second implementer to read the record without the TENSOR Lab or reference parser. Preserve quoted source identifiers, evidence roles, competing assessments, missing data, decision authority and corrections. Return an amended record. Report what was reconstructed, what was lost, and what required human intervention.

**For a standards group.** Freeze a small test set before judging the formats. Compare a CASE profile with extra rules, a typed extension and the existing JSON binding against the same tasks. Use an independent author, a reviewer with CASE experience and a practitioner outside the project. Publish objections, revisions, dissent, ownership terms and compatibility policy. The [governance proposal](../../../proposals/founding-core-v0.1.0/02-governance.md) and [current adoption plan](../../adoption-plan.md) already cover part of this.

| Measure | How to score it |
| --- | --- |
| Time to explain | From receipt to the first correct account of the finding, its basis and its limits. Report failures alongside time. |
| Time to resume | From receipt to identifying the correct next unresolved question and responsible role. Count items reentered. |
| Reassessment | Fraction of eligible judgments another reviewer can evaluate using the same material. List inaccessible evidence separately. |
| Decision coverage | Decisions on a predefined list with a versioned procedure, actor, reasons and authority disposition divided by all eligible decisions. |
| Path variation | Compare branches only for matched inputs and policies. Classify differences as permitted alternatives, justified exceptions, missing context or errors. |
| Record preservation | Count lost links and silently changed meanings. Treat a false negative from an unknown, a false approval or a changed original judgment as a failed exchange. |
| Cost of reuse | Track staff time to adopt a procedure, maintain local mappings and update one source without rewriting the public method. |

**Proposed decision rule.** Advance to a broader pilot only after an independent reader can recover the required meaning, identify deliberate losses and return a correction without overwriting history. Require observable improvement in review time or effort against the existing process without more serious interpretation errors. Publish the sample size, baseline, task order and failures. No such user trial or independent exchange was completed here.

### What I would change first and why

1. Add HCIP to the next revision of the [standards crosswalk](../../../proposals/founding-core-v0.1.0/03-standards-crosswalk.md) and qualify CASE's hypothesis status. These are substantial overlaps. Leave the archived proposal unchanged.
2. Put the cloud procedure and its handoff before the catalog. Review the 56 possible duplicate groups with a practitioner before adding more IDs. Preserve historical aliases and versions.
3. Specify the minimum interoperable meaning of one completed decision. Prototype an explicit CASE profile with validation rules and a documented loss report. Compare it with the existing candidate before choosing a permanent representation.
4. Use the same demonstration in the site and film. Let the viewer discover why the two yes answers still leave a consequential question open.
5. Hold the name decision. **OCIF** already identifies the [Open Canvas Interchange Format](https://github.com/ocwg/ocif-spec/blob/main/spec/v0.7.0/spec.md). That creates a search and developer documentation collision. This is a discovery check only. No name clearance was performed.

**Scope of evidence.** Primary specifications, maintainer documentation, public examples, published essays and the local draft were reviewed. Evidence of a shipped feature is stronger than a proposal and weaker than measured uptake. I found no defensible estimate of the share of teams exchanging complete investigative decisions across vendors. The absence of such a figure cannot establish that nobody does this. The technical tests use synthetic records only. This note makes no change to the standard, site, historical articles or brand.
