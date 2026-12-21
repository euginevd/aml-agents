# Context

The bank every project in the design doc builds for. Fictional, built to read like a typical Australian major bank. It uses the terms of The Open Group Architecture Framework (TOGAF); the Security tab uses the Sherwood Applied Business Security Architecture (SABSA).

*Repo map: each tab of the design doc lands in this repo as below. The repo was built from that doc, and these docs/ copies are the ones kept current. New design starts in the doc and reaches the repo through its Changes tab.*

| Tab | In the repo | Feeds |
| --- | --- | --- |
| Context | docs/context.md | Reference only |
| Vision | docs/intent.md | README pitch and scope |
| Business | docs/spec/business.md | Analyst step and the stub case system |
| Data | docs/spec/data.md | schemas/, data/ generator, masking in app/shared/ |
| Application | docs/spec/application.md | app/agents/, app/workflow/, app/tools/ |
| Technology | docs/spec/technology.md | infra/ (Terraform), flags/, .github/workflows/ |
| Security | docs/spec/security.md | policies/ (Cedar rules, Guardrails profiles) and the threat model |
| Assurance | docs/spec/assurance.md | evals/ (golden set, scorers, red team) and tests/ |
| Delivery | docs/delivery.md | Build order and README |
| Operations | docs/spec/operations.md | docs/runbooks/, dashboards and alarms |
| Decisions | docs/decisions/, one NNNN-short-title.md per row | Reference only |
| Glossary | docs/glossary.md | Reference only |
| Changes | Not copied; work through it, deleting each entry once shipped | Start here |
| Repo only | docs/roadmap.md, docs/system-card.md, docs/lessons.md, docs/guides/, docs/drills/, releases/ | Kept in the repo; no tab |

## 1. Business

- **Name:** Reef Bank Limited, Reef Bank for short. Fictional.
- **Why “Bank”:** in Australia only an authorised deposit-taking institution (ADI) licensed by the Australian Prudential Regulation Authority (APRA) may generally call itself a bank, under the Banking Act 1959. The licence is what lets it take deposits.
- **Why “Limited”:** it’s a public company listed on the Australian Securities Exchange (ASX). A private company would be “Pty Ltd”.
- **Licensed by ASIC:** the Australian Securities and Investments Commission (ASIC) gives it an Australian financial services licence and an Australian credit licence.
- **Reports to AUSTRAC:** the Australian Transaction Reports and Analysis Centre (AUSTRAC) oversees its anti-money laundering and counter-terrorism financing (AML/CTF) duties, including suspicious matter reports.
- **Owners:** shareholders. The board answers to them at the annual general meeting.
- **Head office:** Sydney central business district.
- **Locations:** operations centres in Melbourne and Brisbane, and branches in every state and territory.
- **Customers:** about 8 million, from individuals and small businesses to corporates and institutions, almost all in Australia.
- **Size:** about 30,000 staff, around 700 branches and about A$600 billion in assets. Fictional figures, scaled to a large Australian bank.

## 2. Drivers

What Reef Bank is trying to achieve, and the risks it watches most closely. Fictional, typical of an Australian major bank.

Goals:

- **Digital first:** move most everyday banking to the app and online.
- **Lower cost to serve:** automate manual back-office work, financial crime operations included.
- **Clean record with regulators:** close the AUSTRAC remediation plan and avoid enforcement action.
- **Cloud and AI:** move suitable workloads to Amazon Web Services (AWS) through the landing zone, and use artificial intelligence (AI) where it is safe and measurable.

Top risks:

- **Financial crime:** the bank is used to launder money, or its reports go in late.
- **Cyber and data:** customer data is breached or leaked.
- **Resilience:** a critical operation is disrupted beyond its tolerance level.
- **Third parties:** a material service provider such as AWS fails or changes its terms.
- **Model risk:** an AI system or model gives wrong outputs that people rely on.

**Key assets:** customer data and deposits, the core banking and payment systems, the bank’s licences, and its reputation.

**Risk appetite:** none for breaching AML/CTF law or tipping off a customer; low for cyber, data and resilience risk; moderate for technology change that is tested and can be rolled back.

## 3. Organisation

*Security and risk report up to the board (Reef Bank structure · board down to systems engineer)*

```mermaid
flowchart TD
  B[Board] --> AC[Audit committee]
  B --> RC[Risk committee]
  B --> CEO[Chief executive officer]
  AC --> IA[Internal audit]
  CEO --> BH[Business heads]
  CEO --> CFO[Chief financial officer]
  CEO --> CRO[Chief risk officer]
  CEO --> COO[Chief operating officer]
  CEO --> GC[General counsel]
  CEO --> CPO[Chief people officer]
  CEO --> CIO[CIO or CTO]
  CRO --> AMLCO[AML/CTF compliance officer]
  CRO --> GRC[Governance, risk and compliance]
  CIO --> CISO[Chief information security officer]
  CISO -.-> RC
  CIO --> HC[Head of cloud]
  HC --> PM[Platform manager]
  PM --> SE[Systems engineer]
```

The parts that earn the money, like retail or business banking, are called divisions or business units. Shared support teams, like technology, risk and finance, are called group functions. Departments and teams sit under both.

- **Board:** sets strategy and risk appetite, and oversees the chief executive.
- **Audit committee:** a board committee that oversees financial reporting and internal audit.
- **Risk committee:** a board committee that oversees risk, cyber included.
- **Chief executive officer (CEO):** runs the bank day to day and answers to the board.
- **Business heads:** lead each division and answer to the CEO.
- **Chief financial officer (CFO):** owns finance, capital and reporting.
- **Chief risk officer (CRO):** owns risk and compliance across the bank.
- **Chief operating officer (COO):** runs operations, such as payments processing, contact centres and back office.
- **General counsel:** heads legal and advises the board and executives.
- **Chief people officer:** heads human resources.
- **AML/CTF compliance officer:** the management-level role AUSTRAC requires, who owns the AML/CTF program.
- **Governance, risk and compliance (GRC):** the second line, which sets the rules and checks the first line’s work.
- **Chief information officer (CIO) or chief technology officer (CTO):** owns technology.
- **Chief information security officer (CISO):** owns security, reports to the CIO, with a dotted line to the risk committee.
- **Head of cloud:** runs infrastructure and cloud platforms.
- **Platform manager:** leads a platform engineering team.
- **Systems engineer:** builds and runs the systems, part of the first line.
- **Internal audit:** the third line, independent checks that report to the audit committee.

**Three lines of defence:** the divisions and technology teams are the first line, because they own and run the risk day to day. Risk and compliance is the second line, and internal audit the third.

**Accountability:** under the Financial Accountability Regime (FAR), each executive is a named accountable person. APRA’s Prudential Standard CPS 234 holds the board answerable for information security.

### 3.1 Governance

The forums that approve a new project, in the order it meets them.

- **Investment committee:** approves funding for projects over a set amount, usually in the annual planning cycle.
- **Architecture review board (ARB):** approves solution designs against the bank’s standards and patterns, the landing zone included.
- **Model risk committee:** approves any model, AI included, before use, and sets its risk rating.
- **Change advisory board (CAB):** approves each production change through a change record in ServiceNow.

Each major project reports progress to the board risk committee through its executive sponsor.

### 3.2 Capabilities

What Reef Bank does at the top level, and who owns each part. Each project names the capabilities it changes.

| Capability | Covers | Owner |
| --- | --- | --- |
| Customer onboarding | Opening accounts, identity checks | Retail and business banking |
| Deposits | Transaction and savings accounts | Retail banking |
| Payments | Domestic, international and card payments | Operations (COO) |
| Lending | Home, personal and business loans | Retail and business banking |
| Wealth | Superannuation, investments, advice | Wealth |
| Financial crime | AML/CTF, sanctions, fraud | Risk (CRO) |
| Risk and compliance | Risk management, regulatory reporting | Risk (CRO) |
| Finance | Accounting, capital, treasury | Finance (CFO) |
| People | Hiring, pay, learning | People (chief people officer) |
| Technology | Systems, cloud, security | Technology (CIO) |

## 4. Constraints

- **AML/CTF Act 2006:** the bank must report a suspicious matter to AUSTRAC when it suspects money laundering, terrorism financing, tax evasion or other crime.
- **Report timing:** within three business days of forming the suspicion, or 24 hours for terrorism financing.
- **Tipping off:** nothing may be disclosed that could prejudice an investigation, including that a report is being made. The AML/CTF Amendment Act 2024 reframed the offence, in force from 31 March 2026.
- **Records:** transaction and identification records kept for seven years.
- **Lodging:** through AUSTRAC Online; with no submission application programming interface (API) yet, it stays a human step.
- **CPS 234:** APRA’s information security standard. The bank must notify APRA within 72 hours of a material incident, and within 10 business days of a material control weakness.
- **CPS 230:** APRA’s operational risk standard. It covers critical operations, tolerance levels for maximum disruption, and material service providers such as AWS.
- **Privacy Act 1988:** governs how the bank handles personal information.
- **Penalties:** Westpac paid a A$1.3 billion penalty in 2020, and the Commonwealth Bank A$700 million in 2018, for AML/CTF failures that included late or missing reports.

## 5. Principles

The rules every design must follow, each tied to a driver in section 2. The data and AI policies follow them.

1. **Secure by default:** controls are built in from the start, not added later. Driver: cyber and data risk.
2. **Cloud first:** new workloads go to AWS through the landing zone, unless data or latency rules say otherwise. Driver: cloud and AI goal.
3. **Buy before build:** buy proven products for common needs; build only where it sets the bank apart or keeps control of Restricted data. Driver: lower cost to serve.
4. **Reuse before new:** use shared platforms and patterns before making new ones. Driver: lower cost to serve.
5. **Business owns its data:** every data set has a business owner and a class (section 5.1). Driver: clean record with regulators.
6. **Everything as code:** infrastructure, policy and settings live in Git and deploy through pipelines. Driver: resilience.
7. **People decide:** automation and AI recommend; a person decides anything material (section 5.2). Driver: model risk.
8. **Design for failure:** every critical service has a tested fallback within its tolerance level. Driver: resilience.

### 5.1 Data classes

Every piece of data carries one of four classes, which set where it may live and who may see it.

| Class | Examples | Rules |
| --- | --- | --- |
| Public | Published rates, annual reports, marketing material | Approved for release |
| Internal | Policies, procedures, typology guides | Staff only |
| Confidential | Strategy, internal financials, system designs | Teams that need it; encrypted |
| Restricted | Customer personal and financial data, know your customer (KYC) records, transactions, alerts, SMRs | Stays in Australia; encrypted with bank-held keys; access by named role, logged |

Suspicious matter data (alerts, case notes, SMRs) is Restricted with a tipping-off marker, so only the AML team sees it. Each project maps its own data to these classes.

### 5.2 AI policy

The bank’s responsible AI policy. Every agent project must meet it before the model risk committee approves it. Fictional, based on Australia’s AI Ethics Principles.

1. **Owned:** a named business owner and model owner for every AI system.
2. **Registered:** listed in the model inventory and risk-rated before use.
3. **Human decision:** AI may recommend; a person decides anything that affects a customer, money or a regulatory report.
4. **Approved models:** only models on the approved list, with Restricted data processed in Australia.
5. **Least data:** each step sees only the data it needs, and Restricted data is never used to train models.
6. **Tested:** evaluated and red-teamed before release, and monitored after.
7. **Fair:** outcomes checked for unfair bias across customer groups.
8. **Traceable:** every output traced to its inputs and the versions that made it.
9. **Secure:** its own identity per agent, least privilege, no long-lived keys.
10. **Stoppable:** a tested kill switch and a manual fallback.

Each project shows in its own design how it meets these.

## 6. Baseline

The bank’s whole estate today, at a high level. The systems of record run in two on-premises data centres, AWS joins them over a private link, and some staff tools are bought as software as a service (SaaS). Fictional.

*Systems of record stay on-premises; AWS and SaaS sit beside them (Reef Bank baseline · whole estate at a high level)*

```mermaid
flowchart LR
  subgraph Channels
    APP[Mobile app and internet banking]
    BR[Branches and contact centres]
  end
  subgraph DC[Data centres, active and standby]
    CORE[Core banking]
    PAY[Payments and cards]
    LEND[Lending]
    KYC[Customer and KYC records]
    FC[Financial crime systems]
    DW[Data warehouse]
  end
  subgraph AWS[AWS landing zone]
    HUB[Network hub]
    WL[Workload accounts]
    LOG[Logs and security]
  end
  subgraph SaaS
    M365[Microsoft 365]
    SN[ServiceNow]
  end
  ID[Entra ID] -.-> APP & WL & M365
  Channels --> DC
  DC <-->|private link| HUB
  HUB --- WL
  WL --> LOG
  LOG --> SIEM[Bank SIEM]
  FC -.->|SMRs, by a person| AO[AUSTRAC Online]
```

Staff sign in with Entra ID everywhere. New cloud workloads get their own accounts in the Workloads organisational unit (OU) and reach the data centres over the private link.

- **Channels:** the mobile app, internet banking, branches and contact centres.
- **Data centres:** two on-premises sites, active and standby, running the systems of record.
- **Core banking:** accounts, deposits and transactions; the system of record.
- **Payments and cards:** domestic and international payments, and card processing.
- **Lending:** home, personal and business loans.
- **Customer and KYC records:** who each customer is under know your customer (KYC) rules, their risk rating and normal activity.
- **Financial crime systems:** transaction monitoring, case management and sanctions screening, all bought products.
- **Data warehouse:** reporting, analytics and regulatory returns.
- **AWS landing zone:** built from the landing-zones repo. Control Tower governs every account, and app accounts are vended into the Workloads organisational unit (OU) on request.
- **Network hub:** the infra-network account. Cloud WAN, AWS’s managed wide area network (WAN), joins the accounts, an inspection firewall checks traffic leaving them, a shared endpoints virtual private cloud (VPC) gives private access to AWS services through the hub’s Route 53 Profile, and IP Address Manager (IPAM) hands out address ranges.
- **Logs and security:** a central log archive, shared security tooling, and logs to the bank’s security information and event management (SIEM) system.
- **Private link:** private connections from the network hub to both data centres; nothing crosses the internet.
- **Software as a service (SaaS):** Microsoft 365 for staff, and ServiceNow for IT service and change.
- **Identity:** Entra ID for all staff, including access to AWS through AWS Identity and Access Management (IAM) Identity Center.
- **Regions:** Sydney primary, Melbourne for recovery.
- **Key suppliers:** AWS, the core banking vendor, the financial crime systems vendor, Microsoft and ServiceNow.

### 6.1 Systems

The bank’s main systems, what each does and where it runs.

| System | Used for | Runs in |
| --- | --- | --- |
| Core banking | Accounts, deposits and transactions | Data centres |
| Payments and cards | Domestic, international and card payments | Data centres |
| Lending | Loan origination and servicing | Data centres |
| Customer and KYC records | Identity, risk rating, expected activity | Data centres |
| Transaction monitoring | Rules that raise suspicious activity alerts | Data centres |
| Case management | Alerts, case notes and decisions | Data centres |
| Sanctions screening | Sanctions and politically exposed person (PEP) name matching | Data centres |
| Data warehouse | Reporting, analytics, regulatory returns | Data centres |
| Microsoft 365, ServiceNow | Staff tools, IT service and change | SaaS |
| AUSTRAC Online | Lodging regulatory reports | AUSTRAC’s portal |
