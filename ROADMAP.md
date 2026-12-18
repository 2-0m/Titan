# Roadmap

Mark complete only with verified code/build/test evidence and update PROGRESS.md. Work on one reviewable phase at a time.

- [x] P00 — persistent project context: project brief, agent instructions, decisions, architecture, feature plan, roadmap and progress.
- [x] P01 — inspect Android archive safely and source structure; verify all relevant licenses; identify dependencies, build toolchain and existing backend/AI interfaces. Document source and security audit; attempt reproducible isolated baseline build if safe and possible. Report if source is incomplete, binary-only or incompatible. Do not choose a new framework silently.
- [x] P02 — establish maintainable source tree and development environment; fix baseline build, introduce independent CSTE identity and Arabic/English navigation shell. Use synthetic fixtures; preserve licenses and upstream source.
- [x] P03 — central API, migrations, account and academic model, scoped RBAC, representative lifecycle, admin action audit. Verify cross-scope isolation, revocation and authorization tests. No live student records.
- [ ] P04 — private local library, metadata persistence, import/read/export/delete, per-account isolation, offline behavior. No central uploads. Test airplane mode/device storage failures and uninstall/export implications.
- [ ] P05 — schedules, exams, preparation, notices, approved shared links and cache sync. Integrate scoped admin UI and onboarding; verify all student/administrator flows.
- [ ] P06 — restricted academic AI and study tools, ministerial resources, optional notifications. Confirm provider costs/privacy with owner; test data consent and isolation.
- [ ] P07 — optional community, educational labs and web panel as approved; review access and moderation.
- [ ] P08 — security review, accessibility/performance tests, signed release build, backups/restore drills, pilot with selected students, rollout. Approval required for production or paid resources.

## Next task

P04 remains pending. First agree on account-local retention, guest separation and deletion semantics. Preserve the [P03 integration baseline](PROGRESS.md) and [permission boundaries](academic/README.md). Verify real-device behavior before pilot use. No production deployment or public binary distribution approved.
