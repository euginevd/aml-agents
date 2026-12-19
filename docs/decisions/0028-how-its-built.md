# 0028. How it's built

- Area: Delivery
- Date: 2026-12-19

## Context

The landing-zones repo was built this way and its checks are already written.

## Decision

Same as the landing zone: Claude Code builds from the spec, about one pull request every two hours, merging itself once checks pass. The landing zone's pipeline policy checks are built but off until switched on.

## Why

One proven way of working across both repos.

## Consequences

Workflows for scanners, OPA and Checkov ship with a `.disabled` suffix. Each phase ends with a CHANGELOG entry.

## Status

Accepted
