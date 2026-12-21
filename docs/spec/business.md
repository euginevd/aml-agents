# Business

The target business architecture: how alert triage works once the agents are in (TOGAF Phase B). The bank’s organisation and capabilities are in Context 3; today’s process is in Vision 2.1; who cares and why is in Vision 5.

## 1. Process

The target process, one alert end to end:

1. Transaction monitoring raises an alert, and case management assigns it to an analyst.
2. The agents gather the evidence and draft an SMR or a closure rationale, each fact with its source (Application 1).
3. The analyst reviews the case package and approves, closes, escalates or rejects the draft (Application 10).
4. On approval, the analyst lodges the SMR in AUSTRAC Online before the deadline.
5. An escalated alert goes to an investigator with the full case package.

| Step | Today | Target |
| --- | --- | --- |
| Evidence | Analyst pulls records from each system by hand | Agents pull and cite them; analyst checks |
| Drafting | Analyst writes the narrative from scratch | Drafter writes it; Checker checks every fact |
| Decision | Analyst | Analyst, unchanged |
| Lodging | Analyst in AUSTRAC Online | Unchanged |
| Quality | QA samples closed cases | Checker on every draft, plus the QA sample |
| Failure | Not applicable | Alert goes to the analyst for manual work (Application 9) |

## 2. Roles

| Role | Today | Target |
| --- | --- | --- |
| AML analyst | Gathers evidence and writes | Reviews drafts and decides; stays accountable for each decision |
| AML investigator | Works complex cases | Same, starting from a complete case package |
| QA team | Samples closed cases | Also reviews rejected drafts and Checker fails |
| Compliance officer | Owns the AML/CTF program | Also signs off agent use and owns knowledge and the SMR format |

Two new roles, the model owner and the product owner, are set out in Operations 1.

## 3. Capability

aml-agents changes one capability, financial crime (Context 3.2), owned by Risk (CRO). Inside it, alert triage and SMR drafting change. Transaction monitoring, case management, screening and lodging stay as they are.

## 4. Change

- **Training:** analysts learn to review and challenge a draft, and to reject it with a reason.
- **Procedures:** the AML/CTF program covers agent drafts, the analyst’s sign-off and the manual fallback.
- **Freed time:** how the saved analyst hours are used is for the head of financial crime to decide.
- **Measures:** time per alert, draft acceptance and on-time SMRs, tracked against Vision 3 (Operations 2).
