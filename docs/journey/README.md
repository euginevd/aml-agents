# Journey

How aml-agents goes through Reef Financial Group as a new project, from the first idea to switching it off. Its AI agents investigate anti-money laundering (AML) alerts at Reef Bank, and an analyst decides every one. **Reef, its people, the dates, the record numbers and the approvals are all made up. This is a worked example, and nobody real has signed anything.**

![aml-agents' eight phases: the first four are done, Build and test is under way, and the last three come later](../images/journey.svg)

- **The rules every project follows** are on Reef's [delivery lifecycle](https://github.com/euginevd/reef-architecture/blob/main/docs/lifecycle.md). This page has only what happens on aml-agents: its people, dates, money and choices.
- **How to read it:** every phase has the same five lines. A gate is who says yes before the next phase starts. Who everyone is, by first name, is in Reef's [cast](https://github.com/euginevd/reef-architecture/blob/main/docs/roles.md#4-cast). Two people belong to this project: Maeve (AML analyst) has the idea, and Ruth (head of financial crime) sponsors it and owns the system.
- **Where arch-desk comes in:** aml-agents is the first project to go through [arch-desk](https://github.com/euginevd/arch-desk), Reef's tool for reviewing designs. It counts on arch-desk being live by late August 2027, as [its own journey](https://github.com/euginevd/arch-desk/blob/main/docs/journey/README.md) plans.
- **What's real:** the code is written, and it runs on a laptop with made-up alerts. Nothing is deployed, no board has met, and build or buy is [still open](../decisions/0102-build-the-agent-layer.md). In this story the board picks build, so the later phases have something to show.

| Phase | When | Who said yes |
| --- | --- | --- |
| [1. Initiate](#1-initiate) | 3 to 7 May 2027 | Ruth (head of financial crime) |
| [2. Business case](#2-business-case) | 10 May to 25 June | Grace (enterprise architect) for the review board, then Margot (investment committee's chair) |
| [3. Mobilise](#3-mobilise) | 28 June to 8 July | Ingrid (head of finance), then Ruth (head of financial crime) |
| [4. Design](#4-design) | 12 July to 16 September | Farid (chief risk officer) for the model risk committee, then Grace (enterprise architect) for the review board |
| [5. Build and test](#5-build-and-test) | From 5 October, about 16 weeks | Not finished |
| [6. Transition](#6-transition) | About 16 weeks after the build, with go-live after the first four | Nobody yet |
| [7. Operate](#7-operate) | From go-live, year after year | Not started |
| [8. Retire](#8-retire) | About 3 months, once it's replaced. Its locked records stay for seven years | Not started |

## 1. Initiate

*3 to 7 May 2027. Tracked as a demand in ServiceNow, its record for a new idea that needs money.*

| | |
| --- | --- |
| **Inputs** | A problem: about 500 alerts a day, and analysts spend most of their time gathering evidence, not judging it |
| **Activities** | Walk through one alert from start to finish, and write one paragraph on what's needed and why |
| **Roles** | Maeve (AML analyst): has the idea, and shows where the time goes<br>Ruth (head of financial crime): the sponsor. Owns the money and the result |
| **Outputs** | Demand DMND0010468 |
| **Gate** | Ruth (head of financial crime) backs the idea. Nothing is signed or spent yet |

<details>
<summary>How it went, and the code that came first</summary>

- **The idea:** one alert takes Maeve (AML analyst) about 45 minutes, across several systems, and most turn out to be nothing. Maeve asks whether AI could gather the evidence and draft the report, and leave the decision with the analyst.
- **The code came first:** engineers wrote a first version in December 2026, on made-up data, before anyone had compared it with something on sale. That breaks Reef's rule to [buy before it builds](https://github.com/euginevd/reef-architecture/blob/main/principles/pri-003-buy-first.md). It also came before the AI assessment that Reef's [AI policy](https://github.com/euginevd/reef-architecture/blob/main/policies/pol-002-responsible-ai.md) wants first.
- **What Ruth does about it:** the exception for it, [GEX-14](https://github.com/euginevd/reef-architecture/blob/main/risk/exceptions/gex-14.md), is a draft, and a draft allows nothing. So Ruth (head of financial crime) stops work on the code until the board has decided, which GEX-14 wants by 30 June 2027.

</details>

## 2. Business case

*10 May to 25 June 2027. Tracked in the same demand, which moves to Approved.*

| | |
| --- | --- |
| **Inputs** | Demand DMND0010468<br>The [comparison](../buy-before-build.md) of two products, from December 2026 |
| **Activities** | Write up what's needed, work out what it costs, settle buy or build, and ask for the money |
| **Roles** | Ruth (head of financial crime): writes the case and presents it<br>Maeve (AML analyst): times the work today<br>The AML/CTF compliance officer: says what the law needs. That's anti-money laundering and counter-terrorism financing<br>Grace (enterprise architect): chairs the architecture review board<br>Margot (investment committee's chair): chairs the investment committee |
| **Outputs** | The signed business requirements ([what it's for](../intent.md) and [how the work changes](../spec/business.md))<br>[Decision 0102](../decisions/0102-build-the-agent-layer.md), to build<br>A budget of A$970,000 over three years |
| **Gate** | 24 June: the architecture review board agrees to build<br>25 June: the investment committee approves the money |

<details>
<summary>How it went</summary>

- **The path:** Reef's [full one](https://github.com/euginevd/reef-architecture/blob/main/docs/approvals.md). The cost alone puts it on the middle path, and customer data moves it up one.
- **By 28 May:** Maeve (AML analyst) times a week of alerts, to have something to measure against. Ruth (head of financial crime) goes back to the comparison. One product may fit, so its maker gets [the open questions](../buy-before-build.md#open-for-the-board). The company is real, so this story doesn't make up its answers.
- **11 June:** Ruth signs the business requirements, and sends the review board the comparison and the committee a two-page paper.
- **24 June:** the board's first question is why the code came before the comparison. Ruth says it shouldn't have. Then it picks build, because alerts and reports are Restricted data, and building keeps them in the bank's own accounts. A bought product might do that too, so the board writes its reason down, and says to look again if the product changes.
- **25 June:** the committee ranks the ideas waiting for money. This one goes first, because it helps bring down [a risk that's Too high](https://github.com/euginevd/reef-architecture/blob/main/risk/risks.md#risk-07). Margot (investment committee's chair) sums up: yes, but only the design money is released for now.

**If the board had picked buy:** Procurement would run a tender, and the team would connect a product instead of finishing this code. The gates would stay the same.

</details>

<details>
<summary>What it costs, and what the bank gets back</summary>

An estimate for the worked example, in Australian dollars:

| Work | Days | Day rate | Cost |
| --- | --- | --- | --- |
| Solution architect | 40 | A$1,448 | A$57,920 |
| Two senior engineers, 70 days each | 140 | A$950 | A$133,000 |
| Platform engineer | 35 | A$1,050 | A$36,750 |
| Security engineer | 35 | A$1,075 | A$37,625 |
| Testing, the AI's accuracy included | 60 | A$950 | A$57,000 |
| Allowance for surprises, 20% | | | A$64,459 |
| **To build** | | | **A$386,754, or about A$387,000** |
| To run for three years, at A$194,400 a year | | | A$583,200 |
| **Three years in all** | | | **About A$970,000** |

- **Rates:** the same ones as [arch-desk's case](https://github.com/euginevd/arch-desk/blob/main/docs/journey/business.md#worth-it), which says where they come from.
- **Days:** our own estimate. It counts on the code that's already written, and leaves out the analysts, the project manager and the tech lead.
- **Running:** the budgets for its three cloud accounts, from [its request](https://github.com/euginevd/landing-zones/blob/main/requests/teams/amla.yaml). That's A$10,000 a month for production, and A$3,100 each for dev and test.
- **What the bank gets back:** the target is to cut an alert from about 45 minutes to under 15. At 300 alerts a day, the size of the first group, that's about 150 hours of analysts' time every day. Nobody has measured it yet.

</details>

## 3. Mobilise

*28 June to 8 July 2027. Tracked as project PRJ0010131 in ServiceNow, with the money in the finance system.*

| | |
| --- | --- |
| **Inputs** | The approved demand and budget |
| **Activities** | Name a project manager, open the cost code, bring in the team, and plan the work |
| **Roles** | Marcus (delivery director): runs the project management office, and picks the project manager<br>Petra (project manager): the plan, team, dates and risks<br>Ingrid (head of finance): the money<br>Ruth (head of financial crime): owns the cost code, and signs the plan |
| **Outputs** | The project plan and list of risks<br>The team<br>Cost code cc-4521 |
| **Gate** | 30 June: Ingrid (head of finance) releases the money for the design<br>8 July: Ruth (head of financial crime) signs the project plan |

Who answers to whom:

```mermaid
flowchart BT
  eng["In-house engineers"] --> tm["Their team managers"]
  eng -. "daily work" .-> petra["Petra (project manager)"]
  con["Contractors"] -. "for the contract" .-> petra
  petra --> marcus["Marcus (delivery director)"]
  petra -. "the project" .-> ruth["Ruth (head of financial crime)"]
  maeve["Maeve (AML analyst)"] --> ruth
  ruth -. "money and result" .-> ic["Investment committee"]
  ruth --> bank["Reef Bank's chief executive"]
  comp["AML/CTF compliance officer"] --> bank
  marcus --> cio["Chief information officer"]
  bank --> ceo["Group chief executive"]
  cio --> ceo
```

A solid line is who someone reports to. A dotted line is who they answer to for this project. Reef's [accountability page](https://github.com/euginevd/reef-architecture/blob/main/compliance/accountability.md) sets the lines for the compliance officer, the chief information officer and the bank's chief executive. It doesn't cover the lines for Ruth (head of financial crime), Maeve (AML analyst) or Marcus (delivery director), so those are for this example only.

<details>
<summary>How it went</summary>

- **Team:** Petra (project manager) still has arch-desk until late September, so the two overlap during the design. Procurement runs a small tender for the two engineers, about A$133,000, and the firm that Tara (engineer) works for wins it. Tara comes across when the arch-desk contract ends.
- **Suppliers:** Claude, sign-in and code storage come through ones Reef already uses, so there's nothing new to buy.
- **Meetings:** Ruth (head of financial crime) and Petra (project manager) catch up every week. Petra reports to the project management office every month, before the small steering committee meets.
- **Running costs:** the A$194,400 a year goes in the yearly budget Ruth (head of financial crime) holds.

The money comes in three parts ([how Reef releases it](https://github.com/euginevd/reef-architecture/blob/main/docs/lifecycle.md#3-mobilise)):

| Part | Amount | Released |
| --- | --- | --- |
| Design | A$60,000 | 30 June |
| Build and test | A$263,000 | After the first review says go |
| Allowance for surprises | A$64,000 | Only if the steering committee agrees |

</details>

## 4. Design

*12 July to 16 September 2027. Tracked in the project plan, with every requirement in one log.*

| | |
| --- | --- |
| **Inputs** | The business requirements<br>The plan<br>The choice to build, and the first version of the code |
| **Activities** | Agree the detailed requirements, check the first version against them, redraw what doesn't fit, try the risky parts, and have it all checked |
| **Roles** | Sam (solution architect): owns the design, and pulls the pack together<br>Imogen (solution security architect): writes the threat model with Sam<br>Hugo (cloud security architect): signs the threat model<br>Maeve (AML analyst): says how an analyst really works, and tries the drafts<br>The AML/CTF compliance officer: owns the alert and report data, and checks that nothing could tip off a customer<br>Leila (privacy officer): signs the privacy assessment<br>Noor (model owner): presents the AI assessment<br>Owen (supplier relationship owner): fills in the supplier check<br>Farid (chief risk officer): signs the AI and supplier checks<br>Grace (enterprise architect): chairs the review board |
| **Outputs** | One signed design pack:<br>the solution design ([application](../spec/application.md), [data](../spec/data.md), [technology](../spec/technology.md) and [security](../spec/security.md))<br>the [decision records](../decisions/README.md) for the big choices<br>the [threat model](../spec/security.md#1-threats)<br>the AI check, which starts from the [system card](../system-card.md)<br>the privacy and supplier checks<br>the signed requirements log<br>arch-desk's evidence pack, with the design, the findings and the decision in one file |
| **Gate** | 1 September: the model risk committee agrees to the build, rated High<br>16 September: the architecture review board says go, with the four conditions below |

**Reef's forms:** nobody has filled them in for aml-agents yet, so these links go to the pages that hold the same content today. The privacy and supplier checks don't have a page.

Four must-fix conditions, which have to close before go-live:

| Condition | Owner | Due |
| --- | --- | --- |
| The kill switch stops every agent within five minutes in `amla-test`, and analysts carry on by hand | Noor (model owner) | 26 November 2027 |
| On the real Claude, in Sydney and Melbourne, the agents pass [every mark](../spec/assurance.md#2-evals). That includes a set of alerts analysts wrote, which the builders haven't seen | Noor (model owner) | 17 December 2027 |
| The bank's case system hides a draft until the analyst has decided, and ties each approval to the exact draft | Ruth (head of financial crime) | 17 December 2027 |
| [GEX-05](https://github.com/euginevd/reef-architecture/blob/main/risk/exceptions/gex-05.md), the exception for running in Sydney only, is signed with a new end date, or closed. Today it's a draft that ends before go-live | Tess (head of cloud) | 23 December 2027 |

<details>
<summary>How it went, week by week</summary>

| When | What happens |
| --- | --- |
| 12 July | Sam (solution architect) sends a short questionnaire, and the team under Ruth (head of financial crime) fills it in |
| 15 July | Kickoff. Sam (solution architect) goes through the answers with everyone who has a say. Maeve (AML analyst) works one alert in front of the room |
| 19 to 23 July | Four workshops, of an hour or two each: people, data and systems, security, and what the AI may and may not do |
| 28 July | Ruth (head of financial crime) and the AML/CTF compliance officer sign the requirements log. Only then does Sam (solution architect) look at the first version of the code |
| 2 to 20 August | A trial in an Amazon sandbox account, on made-up alerts. It's the first time the six agents run on the real Claude and not a stand-in |
| 5 August | The board takes an early look at the high-level design. It's advice, not a yes |
| 9 August to 3 September | The detailed design, with the checks beside it. Farid (chief risk officer) signs the supplier check on 19 August, and Leila (privacy officer) signs the privacy one on 25 August |
| 30 August | arch-desk has just opened, and this is the first project in it. Sam (solution architect) sends the design in. The AI reviewers draft their findings, and Sam fixes what they found |
| 1 September | Noor (model owner) takes the AI assessment to the model risk committee, and Farid (chief risk officer) signs it for the build only |
| 2 September | Hugo (cloud security architect) signs the threat model |
| 9 September | The pack goes to the board a week ahead |
| 16 September | The first review: about ten slides, then questions, mostly on tipping off and what happens when the AI is wrong. Grace (enterprise architect) signs the decision in arch-desk |

- **What Sam (solution architect) starts from:** Reef's [AI agent blueprint](https://github.com/euginevd/reef-architecture/blob/main/blueprints/ai-agent.md). The [steps](https://github.com/euginevd/reef-architecture/blob/main/docs/lifecycle.md#4-design) are the same on every project.
- **What arch-desk picks up:** GEX-05 ends before go-live, which becomes a condition. Two more become advice. One log of the agents' prompts and answers has [no time limit](../guides/production.md#2-get-the-landing-zone-ready), and it holds customer data. The monthly cost alarm is [set to US$10,000](../decisions/0120-monitoring-and-cost.md) when the budget is A$10,000.
- **What goes into arch-desk:** the design only. No alert, customer or report ever does.
- **Why it's rated High:** its drafts shape reports to the Australian Transaction Reports and Analysis Centre (AUSTRAC), the money laundering regulator. The committee looks again [every six months](https://github.com/euginevd/reef-architecture/blob/main/risk/ai-systems.md#how-theyre-rated), not every year.
- **Which Claude:** today's versions could end from [22 September 2027](https://github.com/euginevd/reef-architecture/blob/main/docs/costs.md#31-published-dates), before the build starts. So the design names the families, Haiku, Sonnet and Opus, and the build uses the newest of each that Amazon keeps in Australia.

</details>

## 5. Build and test

*From 5 October 2027, for about 16 weeks, with two weeks off at Christmas. That's the two engineers' 70 days each. Tracked as issues on the team's board, with the money and dates in ServiceNow. It isn't finished.*

| | |
| --- | --- |
| **Inputs** | The signed design pack and its conditions<br>The build money, released after the first review |
| **Activities** | Get the cloud accounts, deploy what's written, build what's missing in two-week blocks, review every change, test on the real Claude, and fix the faults |
| **Roles** | Petra (project manager): the plan, money and risks<br>Ravi (tech lead): owns how it's built, and reviews the code<br>Tara (engineer): the agents, their prompts and the workflow<br>A second engineer: the tools, and the link to the bank's systems<br>A platform engineer, part-time: the cloud accounts and pipelines<br>A security engineer, part-time: attacks it, and signs off its security<br>A tester: the test plans, and people trying it<br>Sam (solution architect) and Imogen (solution security architect), part-time: check the build matches the design<br>Noor (model owner): the AI's marks, and two of the conditions<br>Maeve (AML analyst) and other senior analysts: write the unseen alerts, check the answers and try the drafts<br>Ruth (head of financial crime): accepts the results |
| **Outputs** | A tested release in `amla-test`<br>Dated test results, and the security sign-off<br>The [runbooks](../runbooks/README.md), and the start of the handover<br>The updated design and decisions<br>The change request for go-live, ready to raise |
| **Gate** | Ruth (head of financial crime) signs the test results. Not signed yet<br>All four conditions have to be closed. None is yet |

**So far:** [Status](../../README.md#status-and-evidence) says what works today, and [Control status](../guides/assurance-status.md) has what's been tested and how. [Delivery](../delivery.md#1-build) has the nine steps the first version was built in.

<details>
<summary>How the team gets its cloud accounts</summary>

| Step | Who | What happens |
| --- | --- | --- |
| Ask | Ravi (tech lead) | On 5 October, sends in the request for `amla-dev`, `amla-test` and `amla-prod`, with a budget for each. It was written in December 2026 as RITM0012345, so Ravi brings it up to date |
| Approve | Ruth (head of financial crime) | Says yes as the system's owner. Security and risk do too, because the data is Restricted |
| Check | The pipeline in landing-zones | Checks the request, recommends Amazon Web Services and estimates the cost |
| Merge | The platform team | Reviews the request and merges it |
| Create | The pipeline | Makes the accounts. `amla-prod` also waits for an approved change and a production approval |
| Hand over | The pipeline | Checks each account, and closes the ticket |

**What Ravi (tech lead) gets back:** the three accounts, a private network, a gateway for the agents' tools, a deploy role that trusts only this repo, read-only access to look around, a budget with alerts, and Reef's guardrails already on. The list is in [Dependencies](../spec/dependencies.md#1-landing-zone), and the full steps are in landing-zones' [Workload vending](https://github.com/euginevd/landing-zones#workload-vending). The ServiceNow part is designed there, not built.

**The timing:** the accounts arrive in the first week. **That's the story. In real life the landing zone is only code, and nothing runs on it yet.**

</details>

<details>
<summary>How it runs, from day one</summary>

| When | What it looks like |
| --- | --- |
| Day one | Everyone gets their login. Ravi (tech lead) asks for the accounts, and turns on the rule that a person approves every change. Until now a coding agent could merge its own work ([GEX-01](https://github.com/euginevd/reef-architecture/blob/main/risk/exceptions/gex-01.md)) |
| Weeks 1 and 2 | The accounts arrive. The security scans that were switched off go on, one at a time. The first version goes to `amla-dev`, and each agent starts and answers |
| Weeks 3 to 11 | Two-week blocks. Each ends with Maeve (AML analyst) trying something that works: one money mule alert from start to finish, then all four kinds, then a full day's worth. The kill switch is due by 26 November, and the AI's marks and the case system by 17 December |
| Weeks 12 and 13 | Christmas and New Year. Nothing is deployed |
| Weeks 14 to 16 | Full testing in `amla-test`, then Maeve and the other analysts try it |

**One change:** an engineer picks up an issue, works on their own computer with made-up alerts, and opens a pull request. The scans and tests run, and Ravi (tech lead) reads it and says yes. When it's Ravi's own change, Tara (engineer) does. A change to a prompt or a tool also has to pass 500 made-up alerts. The pipeline takes it to dev, then to test.

**No real alert leaves production.** Dev and test use made-up customers and stand-ins for the bank's systems, so the build never sees a real one.

| Test | Who | What it shows |
| --- | --- | --- |
| Automatic tests | The engineers, on every change | Each part works, and nothing old broke |
| The AI's accuracy | Noor (model owner) and the tester, on 500 made-up alerts and the unseen set | At least 90% of its recommendations match the right answer, every fact is backed by a record, and no real suspicion is marked to close ([Assurance](../spec/assurance.md#2-evals)) |
| Fairness | Noor (model owner) | No customer group scores more than 5 points below the average |
| Attacks | A security engineer, and someone who didn't build it | It can't be tricked, reach another customer or tip anyone off. Today's 39 attacks grow to cover [all ten risks](https://github.com/euginevd/reef-architecture/blob/main/standards/std-031-agent-evaluation.md) Reef asks for |
| Speed and cost | The engineers | A draft within 15 minutes, inside each alert's limit |
| Recovery | The platform engineer | It's back within four hours |
| People trying it | Maeve (AML analyst) and other analysts | It saves them time, and they can tell when it's wrong |

**The marks are set first.** The head of model risk and the AML/CTF compliance officer sign them before the test runs, so nobody can move them after ([decision 0114](../decisions/0114-releases.md)).

</details>

<details>
<summary>When work goes back a phase</summary>

Reef's page has [the rule](https://github.com/euginevd/reef-architecture/blob/main/docs/lifecycle.md#delivery-lifecycle) for each one. On aml-agents it looks like this:

- **A library is swapped:** Sam (solution architect) signs it off, and updates the design or the decision record.
- **An agent needs to read a new bank system:** back to the architecture review board before anyone builds it.
- **The attack tests find something the design missed:** Sam (solution architect) and Imogen (solution security architect) fix the design first.
- **The AI misses a mark on the real Claude:** the team fixes the prompts and runs the whole test again. The mark doesn't move.
- **It runs late or costs more:** Petra (project manager) takes it to the steering committee. If the A$64,000 allowance isn't enough, Ruth (head of financial crime) goes back to the investment committee.

</details>

## 6. Transition

*About 16 weeks after the build: four to get ready, eight in shadow, then four of extra help. Tracked as a normal change in ServiceNow. It hasn't started, so this is how it will run.*

In shadow, the agents draft for real alerts, but an analyst sees a draft only after they've decided. The [rollout](../roadmap.md#rollout) has all four stages.

| | |
| --- | --- |
| **Inputs** | The tested release and its results<br>The runbooks |
| **Activities** | Set up production, connect the bank's real systems, train people, hand over to support, pass the second review, go live in shadow, then let analysts use the drafts |
| **Roles** | Petra (project manager): the go-live plan<br>Ravi (tech lead): raises the change request, and runs the day<br>Joel (support lead): leads the support team, and takes aml-agents on<br>Noor (model owner): takes the AI back to the model risk committee, and compares the drafts in shadow<br>Maeve (AML analyst): trains the other analysts<br>The AML/CTF compliance officer: adds the agents to the bank's AML/CTF program, and decides when analysts can see drafts<br>Ruth (head of financial crime): accepts the risk that's left, if it's Medium or lower<br>Grace (enterprise architect): chairs the second review |
| **Outputs** | The signed go-live checklist (the [production guide](../guides/production.md) has the steps)<br>A signed [release record](../../releases/README.md) for that exact version<br>The approved change<br>A live system, with an owner and a support team<br>The shadow results<br>The signed handover |
| **Gate** | Grace (enterprise architect) signs the checklist, for the review board<br>The model risk committee says the AI can be used<br>The change advisory board approves the change<br>After shadow, the AML/CTF compliance officer says analysts can use the drafts<br>None of these has happened |

<details>
<summary>How it will run</summary>

| When | What happens |
| --- | --- |
| Week 1 | Ravi (tech lead) and Joel (support lead) rehearse [going back a version](../runbooks/roll-back.md), and time it. Someone sets off a test alarm, and Reef's security team confirms it arrived |
| Weeks 1 and 2 | The pipeline puts the release in `amla-prod`, with the agents switched off. The team checks the bank's real systems against their stand-ins. The support team works beside Ravi and Tara (engineer), and fixes practice faults |
| Weeks 1 and 2 | The team connects `amla-test` to arch-desk, and its AI analysts [test the build](https://github.com/euginevd/arch-desk/blob/main/docs/analysts.md) against the signed design. Grace (enterprise architect) signs the result there |
| Week 2 | Petra (project manager) sends the checklist to the board a week ahead, with proof for each answer. Noor (model owner) goes back to the model risk committee |
| Week 3 | The board holds its second review. Maeve (AML analyst) runs the training: how to check a draft, how to reject one and why, and how to work with no draft at all |
| Week 4 | Security, model risk and compliance each sign the release record, as three different people. Ravi (tech lead) raises the change request, and the change advisory board approves it or asks for more |
| The day | Shadow starts on a quiet morning, for retail customers only. The team checks that one alert goes all the way through, and that its draft stays hidden |
| Weeks 5 to 12 | Shadow. Analysts work as normal. Each week Noor (model owner) and Maeve compare the drafts with what analysts decided, and Petra reports what an alert really costs |
| End of week 12 | If at least 80% of drafts match, and none would have closed a real suspicion, the AML/CTF compliance officer signs. If not, it stays in shadow |
| Weeks 13 to 16 | Analysts use the drafts for one kind of alert: structuring, where someone splits cash into deposits just under the A$10,000 reporting limit. Ravi and Tara stay on to fix what breaks, with a short catch-up each day |
| The end | Joel (support lead) and Ruth (head of financial crime) sign that support has taken aml-agents on. The contract for Tara finishes, Petra hands back what's left of the budget, and the project closes |

**What it costs:** the second engineer's contract ends with the build. Tara (engineer) works full time for eight weeks and one day a week in shadow. That's about A$46,000 from the allowance, once the steering committee agrees.

**If an alert costs more than about A$1.11:** production's A$10,000 a month [won't cover](../decisions/0120-monitoring-and-cost.md) the first group, which is about 300 alerts a day. Ruth (head of financial crime) either sends the agents fewer alerts or asks for more money, before analysts start using the drafts.

**If it goes wrong:** the kill switch sends every alert back to analysts, with no draft. A failed check on the day goes back a version, and the team picks another day. An open must-fix condition sends it back to [Build and test](#5-build-and-test).

</details>

## 7. Operate

*From go-live, year after year. Tracked as incidents and changes in ServiceNow. It hasn't started, so this is how it will run.*

| | |
| --- | --- |
| **Inputs** | The live system<br>The runbooks |
| **Activities** | Fix faults, patch it, add one kind of alert at a time, practise stopping it, watch the cost and the AI, and review it every year |
| **Roles** | Ruth (head of financial crime): owns it, and pays from the bank's yearly budget<br>The product owner in financial crime technology: picks what gets fixed or built next<br>Maeve (AML analyst) and the other analysts: decide every alert, and lodge each report by hand<br>Joel (support lead): the support team answers when it breaks<br>Noor (model owner): watches how well the AI does, and reports every month<br>The AML/CTF compliance officer: answers to AUSTRAC for how the agents are used<br>Owen (supplier relationship owner): watches Amazon and the other suppliers<br>Farid (chief risk officer): signs the AI check again every six months, and the supplier check each year<br>Leila (privacy officer): signs the privacy check again each year |
| **Outputs** | Incident and change records<br>A model risk report each month<br>Dated [drill records](../drills/README.md)<br>The benefits check<br>The new sign-offs beside the old ones |
| **Gate** | The AML/CTF compliance officer says yes to each new kind of alert<br>Every year Ruth (head of financial crime) decides to keep it, replace it or retire it |

<details>
<summary>What happens, and how often</summary>

Some of these are Reef's ([Operate](https://github.com/euginevd/reef-architecture/blob/main/docs/lifecycle.md#7-operate)), and the rest are this app's own ([Operations](../spec/operations.md)):

| When | What |
| --- | --- |
| Every hour | Plain code checks six warning signs, such as a draft that could tip someone off, and pages the engineer on call |
| Any day | Joel (support lead) and the support team fix a fault, or call the engineers. An approval that's too fast to have been read goes to a supervisor. Suspected tipping off has its own [runbook](../runbooks/suspected-tipping-off.md), which starts with the kill switch |
| Every month | Noor (model owner) reports how often analysts disagreed with the AI. Ruth (head of financial crime) and Joel look at the cost against the A$194,400 a year, whether it was up when people needed it, and open risks |
| Every quarter | Joel's team tests the kill switch. Managers check who has which access. Model risk checks a sample, to see that a person made each decision |
| Every six months | The model risk committee looks again. The team practises losing Sydney |
| Every year | The team talks through a practice [tipping-off incident](../runbooks/tabletop-tipping-off.md). Model risk checks the AI again from scratch, and the product owner goes over the [plan to leave Amazon](../runbooks/aws-exit.md) |
| Once, six months in | Ruth (head of financial crime) tells the investment committee whether alerts got faster, and whether every report went in on time |

**How it grows:** structuring alerts have to meet the [targets](../intent.md#success-measures) for three months. Then the other three kinds follow, one at a time: money mules, money passing straight through, and high-risk transfers overseas. Each one goes through shadow first. The bank adds business customers once an alert costs under A$1.50 and the budget covers it.

**What a change looks like here:**

- **Small:** a new version of Claude. It gets its own release, passes every mark and is signed by security, model risk and compliance. The team starts at least six months before the old one could end.
- **Medium:** a fifth kind of alert. Sam (solution architect) checks the design first, and model risk checks the AI again.
- **Big:** using the agents for something else, such as sanctions checks or fraud. That's a new idea, back at Initiate.

</details>

## 8. Retire

*About 3 months, once the bank chooses to stop using it. Tracked as a small project in ServiceNow. No date is set, so this is how it will run.*

| | |
| --- | --- |
| **Inputs** | Ruth (head of financial crime) decides on retire at the yearly review, or a new project has replaced aml-agents |
| **Activities** | Move alerts off it, keep or destroy the records, cut access, and close the costs |
| **Roles** | Ruth (head of financial crime): decides, and signs that it's done<br>Joel (support lead): the support team switches it off<br>The AML/CTF compliance officer: takes the agents out of the bank's program, and says which records stay<br>Leila (privacy officer): signs that personal data is gone, apart from what the law keeps<br>Owen (supplier relationship owner): ends the contracts nothing else uses<br>Ingrid (head of finance): closes the cost code |
| **Outputs** | Proof that the data and access are gone<br>Seven years of audit records, locked and still readable<br>The system marked as retired<br>What was learnt |
| **Gate** | Ruth (head of financial crime) decides to retire it<br>The change advisory board approves the switch-off |

<details>
<summary>How it will run</summary>

It follows Reef's [six steps](https://github.com/euginevd/reef-architecture/blob/main/docs/lifecycle.md#8-retire). What's particular to aml-agents:

- **If a product replaces it,** that's a project of its own from Initiate. One kind of alert moves across at a time, and aml-agents keeps running until the last one has.
- **Analysts can always carry on.** They practise it every quarter, so no alert waits for the switch-off.
- **Open alerts are finished first.** No new ones go to the agents after the date.
- **Switched off for two weeks** with the kill switch, before anything is deleted.
- **Kept:** the audit record of every alert, for seven years. It's locked, so nobody can delete it early. That means `amla-prod` stays open with nothing else in it, and closes once the last record's time is up. The reports themselves are in the bank's case system, which carries on.
- **Destroyed:** the agents' traces, their knowledge base, and `amla-dev` and `amla-test`. The key that opens the audit record goes last.
- **Cut:** the six agents' identities, their way into the bank's systems and the pipeline's roles.
- **Updated:** Reef's [systems page](https://github.com/euginevd/reef-architecture/blob/main/systems/aml-agents.md), its [AI list](https://github.com/euginevd/reef-architecture/blob/main/risk/ai-systems.md#ais-01) and its supplier list.

</details>
