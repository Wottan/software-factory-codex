# Workflow: create-product

Trigger: create a new product from an idea.

0. Confirm `products/<slug>` exists or create via `scripts/new-product.ps1`.
1. Product analyst drafts PRD in `products/<slug>/docs/product/requirements.md`.
2. Architect drafts context diagram, ADRs, OpenAPI and first database model.
3. Show the product brief, assumptions, MVP and work plan; **STOP for human approval**.
4. Implement a first vertical slice: one backend use case, database migration, React view and tests.
5. QA runs relevant unit/integration/UI tests and reports evidence.
6. Security and reviewer inspect changes (read-only).
7. Fix blockers, rerun checks and assemble a delivery report.
8. Do not deploy without approval; prefer local demo first.

Cost control: default sequential tasks; only delegate independent research/review to subagents. Parallel edits require isolated worktrees.
