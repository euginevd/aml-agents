# 0068. Flags through the AppConfigData API

- Area: Platform
- Date: 2026-12-19

## Context

Decision 0064 planned to bake the extension into the workflow image, but the extension is published as a layer or as a binary pulled with credentials at build time. The API needs only boto3, which the image already has, and the appconfigdata endpoint is on the landing zone's hub list.

## Decision

The step Lambdas read flags through the AppConfigData API (StartConfigurationSession once per warm Lambda, then GetLatestConfiguration each step), keeping the last document when AppConfig reports no change. This replaces the AppConfig Lambda extension named in decision 0064.

## Why

Closest to Platform 6: flags read fresh at every step, so the kill switch reaches runs already going.

## Consequences

Each step makes one small API call (polls no more than every 15 seconds per Lambda instance), well inside AppConfig's quotas at this volume. The reader is tested with a fake client; the steps' role already allows both calls.

## Status

Accepted
