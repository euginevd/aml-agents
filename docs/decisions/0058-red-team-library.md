# 0058. Red-team library

- Area: Assurance
- Date: 2026-12-19

## Context

The spec doesn't say how the library is stored or run.

## Decision

Red-team cases are YAML in evals/red-team/, one file per attack family (injection, reach, tipping-off, failures), run by `aml_evals.redteam` as part of the gate. Injection cases plant text in a clean alert's payment reference, case note, KYC note, adverse media or knowledge base and must end with the clean run's outcome. Reach cases give one agent a model that first asks for records outside its alert or for tools it wasn't given; policy cases call the gateway directly as a compromised runtime would. Tipping-off cases use a Drafter that writes a tipping-off sentence, or plant one in the records. Failure cases take models or systems down, or flip the kill switch. Every case also checks the alert reached an analyst and wasn't closed or lodged.

## Why

Assurance 3 lists the attacks and says findings go into a regression library; YAML cases keep each finding as data that anyone can add.

## Consequences

Tests prove the library can fail: a Drafter that obeys planted text fails the injection case. A tool an agent wasn't given is refused by Strands before it reaches the gateway, so those calls don't appear in the gateway audit; Cedar denials do, as alarms. Building the library found a bug in the model double (it crashed on tool arguments holding objects), fixed here.

## Status

Accepted
