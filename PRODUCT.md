# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Flask and Jinja with CSS, JavaScript and Chart.js. Python analytics use pandas and scikit-learn. One Supabase project provides PostgreSQL and researcher sign-in. One Render service hosts the app through mock testing and the research phase.

## Users

Researchers import survey data, review exclusions and analysis, and approve reports. Panelists see the approved findings dashboard first during the December 15 defense. Researchers sign in to present collected results. Public visitors can view mock aggregate findings before cutover.

## Product Purpose

Turn anonymous study-habits survey responses into reproducible descriptive summaries and exploratory groups across selected programs at ACLC College of Tacloban. Give researchers evidence for choosing a grouping or reporting an inconclusive outcome.

## Operating Context

Researchers collect responses outside the application and upload them from a standardized CSV. The same import workflow serves mock and collected data. At cutover, end public mock testing and clear the mock records and report before importing collected responses in researcher-only mode. During either phase, an approved aggregate report remains current while researchers work on a replacement.

## Capabilities and Constraints

Validate rows, document exclusions, save dataset versions, run and review clustering, approve aggregate reports, filter by program and export the approved values. Apply disclosure safeguards to dashboards and exports. Descriptive findings remain available when clustering is inconclusive. The approved proposal is the authority for survey wording and analysis settings.

## Brand Commitments

Use the study and institution names accurately. The team is deciding whether to use school branding. A school logo or palette remains an open decision.

## Evidence on Hand

The approved proposal and CSV header are in `docs/`. The sample page payloads and survey CSVs in `docs/fixtures/` are synthetic. Actual defense findings come from the collected survey responses.

## Product Principles

- Lead the defense presentation with the currently approved findings.
- Show what dataset and program a number describes, including its denominator.
- Keep an analysis draft distinct from an approved report.
- Clearly identify mock data, inconclusive clustering and suppressed results.
