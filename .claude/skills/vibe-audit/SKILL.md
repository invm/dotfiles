---
name: vibe-audit
description: On-demand legal and security exposure audit of a repo, based on 9 common vibecoded-app risks (privacy policy, frontend API keys, SMS consent, row-level security, kids' data, Google Fonts, spending limits, face scans, chatbots). Use when the user says "vibe-audit", "audit", or asks what could get the app sued or exploited. Read-only.
---

# vibe-audit

Read-only audit. Change nothing. Not legal advice; exposure depends on where the company and its users are.

## Steps

1. Read the repo first: package manifests, config, env handling, DB schema or migrations, routes, UI, deploy config. Do not assume what the product does.
2. For each item below, mark: violated (cite file:line), compliant (cite evidence), or not applicable (say why).
3. Output one table: item, verdict, evidence, suggested fix.
4. Finish with unresolved questions. Wait for approval before any edit.

## Items

| # | Risk | What to check |
|---|------|---------------|
| 1 | No privacy policy | Policy page exists, is linked from footer and any signup or download flow, and matches data actually collected |
| 2 | API key in frontend | Secrets in client bundle, `NEXT_PUBLIC_*`/`VITE_*` env vars, committed `.env`, keys in git history. Public keys must be restricted by referrer or quota |
| 3 | Texts without consent | SMS or marketing messages sent without recorded opt-in |
| 4 | No row-level security | Every table reachable from a client has RLS enabled with policies. Check migrations for tables without it |
| 5 | Kids' data | Product reachable by under-13 users with no age gate or parental consent |
| 6 | Google Fonts from Google servers | `fonts.googleapis.com`, `fonts.gstatic.com` in HTML, CSS, or config. Fonts should be self-hosted |
| 7 | No spending limit | Billing caps or alerts on hosting, DB, and paid APIs. Unbounded public endpoints that trigger paid calls |
| 8 | Face scans without consent | Biometric capture or face recognition without explicit consent |
| 9 | Chatbot invents policy | Chatbot can state refund, pricing, or legal terms without grounding in the real policy and a disclaimer |

## Reported exposure

Figures are as reported in the source video, not verified by this skill. State them as "reported", with the source, never as fact.

| # | Reported exposure | Case |
|---|-------------------|------|
| 1 | up to $2,500 per download | California v. Delta app (2012) |
| 2 | $15,400 | Public Gemini key, solo dev (2026) |
| 3 | $500 per text, $1,500 if intentional (TCPA) | none given |
| 4 | up to $799 per user after breach (CCPA) | Moltbook Supabase DB left open (Feb 2026) |
| 5 | $150k; COPPA up to $53,088 per violation | HyperBeard, FTC (2020) |
| 6 | EUR 100 per visitor | Munich court (2022) |
| 7 | $104,500 | DDoS on free Netlify site, waived after going viral |
| 8 | $1,000 per person, $5,000 if reckless (Illinois BIPA) | none given |
| 9 | CA$812 | Air Canada chatbot (CBC, Feb 2024) |

## Out of scope

SMS rate limiting is deliberately not an item.
