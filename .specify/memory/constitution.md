<!--
Sync Impact Report
Version change: template → 1.0.0 (initial project constitution)
Modified principles: none (initial adoption)
Added sections: Core Principles, Product and Release Boundaries, Technology and Architecture,
  Development Workflow, Governance
Removed sections: none
Follow-up TODOs: Confirm the original ratification date.
-->

# AnunciosYa Constitution

## Core Principles

### I. Quality and User Value
Every change MUST support a defined user outcome and meet acceptance criteria before release.
Code MUST use clear names, focused modules, consistent formatting, and actionable error handling.
Quality is demonstrated through automated tests and review, not assumed from successful startup.

### II. Security and Privacy by Default
The system MUST validate and constrain all untrusted input at API boundaries, use safe database
queries, and avoid exposing credentials, secrets, or sensitive data in responses and logs.
Authentication MUST establish advertiser identity; authorization MUST enforce ownership and
least privilege on every protected operation. Public browsing MUST NOT require registration.

### III. Modular, Contract-Driven Architecture
Frontend and backend MUST remain separate applications connected through a documented REST API.
Backend modules MUST group related domain behavior and data access; frontend modules MUST keep
presentation separate from API communication and reusable domain behavior. API schemas and
validation MUST be explicit and consistent across the boundary.

### IV. Tested Changes
New behavior and defect fixes MUST include automated tests at the appropriate unit, API
integration, or end-to-end level. Tests MUST cover authorization boundaries and relevant error
paths, not only successful flows. PostgreSQL-backed integration tests MUST verify persistence
and database constraints for affected behavior.

### V. Accessible Responsive Experience
Both advertiser and public-user experiences MUST work on mobile, tablet, and desktop viewports.
Layouts MUST adapt without horizontal overflow for core workflows. Interactive controls MUST
have clear labels, keyboard access, visible focus, and semantic structure.

## Product and Release Boundaries

The product serves regional labor, commercial, and services advertisements through two
experiences: authenticated advertisers manage their own advertisements, and common users browse
public advertisements without mandatory registration.

Release 1 covers iterations 1 and 2 and stories HU-01, HU-02, HU-03, and HU-06. New advertisements
MUST be created as drafts and MUST NOT become publicly searchable merely by being created.
Search and browsing MUST use public demonstration advertisements until publication behavior is
specified and authorized.

Payments, moderation workflows, and automatic advertisement expiration are explicitly out of
scope for Release 1. They MUST NOT be implemented as implied or incidental behavior; later scope
requires an approved specification and plan.

## Technology and Architecture

The frontend MUST use React, Vite, TypeScript, and Tailwind CSS. The backend MUST use Python and
FastAPI, with PostgreSQL as the local relational database. The system MUST expose a REST API and
keep frontend and backend deployable and testable as separate applications.

Database schema changes MUST be explicit, reviewable, and compatible with the supported local
development workflow. Configuration and secrets MUST be kept out of source code; local setup
MUST document required configuration without committing secret values.

## Development Workflow

Each feature MUST have a specification and acceptance criteria before implementation. Plans and
tasks MUST honor this constitution's release boundaries and architecture. Pull requests or
equivalent reviews MUST include relevant tests and document meaningful API, schema, or behavior
changes.

Before a change is considered complete, the responsible contributor MUST run the relevant
automated checks and report any checks that could not be run. Changes MUST be reviewed for
regressions in responsive behavior, public access, authentication, authorization, and data
ownership where applicable.

## Governance

This constitution is the governing standard for AnunciosYa specifications, plans, tasks, and
implementation. Amendments require a documented rationale, review of affected principles and
release scope, and an update to the version and amendment date. Versioning follows semantic
versioning: MAJOR for incompatible governance changes, MINOR for new or materially expanded
principles or sections, and PATCH for clarifications that do not change obligations.

Every feature review MUST check compliance with relevant principles. Any exception MUST be
explicitly documented with its rationale, scope, risk, and approval before implementation.
Unresolved conflicts MUST be settled in favor of security, data ownership, and the stated release
boundaries.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): confirm original adoption date | **Last Amended**: 2026-11-17
