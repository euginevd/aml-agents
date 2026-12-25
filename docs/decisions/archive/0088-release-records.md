# 0088. Release records: a signed go-live decision per version

**Status:** Superseded by [0114](../0114-releases.md), 25 December 2026. Accepted 20 December 2026.

## Context

Assurance 1 says model risk and the compliance officer sign off each rollout stage, and decision 0010 puts an approval between the eval gate and shadow. Neither said where the sign-off lives, what it covers, or how the pipeline knows it happened. A prod deploy needed only a GitHub environment approval, which says someone clicked, not that security, model risk and compliance each looked at the eval results for that exact setup.

## Decision

1. Each release version gets a record, `releases/<version>.yaml`: its setup hash (decision 0087), the eval run (link, date, result, report hash, and Bedrock, since a model double run proves nothing about the model), the criteria file it was judged against with its hash, the go-live decision (go, go-with-conditions or no-go), any conditions, and a sign-off by role: security, model risk and compliance, each with a name and a date.
2. A record is signed when every field is there, the criteria file is unchanged since, each role signs as a different person, each sign-off is on or after the eval run, and the decision is go or go-with-conditions.
3. A condition is an exception, and every exception carries an expiry date. After it, the record stops counting: the gate refuses the next prod deploy, and the stamp carries the date so the running workflow reports setup drift and raises the `setup-drift` alarm until the record is signed again.
4. The prod deploy job runs `scripts/release_gate.py` before it gets credentials, and stops unless a signed record names the setup hash of the commit it's deploying. `just check` checks every record's shape. Dev and test aren't gated: the eval run a record cites happens there, before anyone can sign.
5. People only: CODEOWNERS gives `releases/` to named people, AGENTS.md rule 9 says only people write or sign records, and `.claude/settings.json` denies agents edits to them.

## Rationale

A record in the repo is reviewed, versioned and in the audit history like the code it approves, and the gate ties the approval to the exact setup, so changing a Cedar policy after sign-off (which forces a new version) also forces a new sign-off.

## Alternatives

- GitHub environment approval alone: no record of who signed for which role, or of what they approved.
- An external approval system: the bank may have one, and the record can link to it, but the gate still needs something in the repo to check.

## Implications

- Prod needs three people for every behaviour change, on top of the environment approval. That's the bank's model risk process; the pipeline now checks it happened.
- Security joins model risk and compliance as a signer, which the spec now says in Assurance 1.
- The gate trusts names and dates typed into a reviewed file; it doesn't verify identities. In a bank the CODEOWNERS teams and branch protection do that, and the record could carry signed commits.
- An expired condition alarms in prod but doesn't stop the agents: the kill switch stays a person's call.
