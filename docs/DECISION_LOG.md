# Decision Log

v1 handover adopts architecture v0.2 over v0.1 where conflict exists. Confirmed by user: current single anterior shoe cluster; support single and multiple cameras. Provisional: positive inversion, 20 N IC, static reference, 1080p60, candidate models, capture views. Proposed by assistant: Python 3.11 core, CLI-first, separate model environments, synthetic CI. Unresolved: exact MotionMonitor model, thresholds, validation tolerances, sample size, device compatibility. Rejected: treating historical Virginia rearfoot model as current, equating 2D and 3D, mandatory custom accessory, autonomous diagnosis. All clinical use research-only.

## Initialization and M1

| Decision | Status and rationale |
| --- | --- |
| Public engineering repository | Owner confirmed public Apache 2.0. Preserve existing license and exclude original archives, lab images, participant data, weights and credentials. Publish the current architecture as text. |
| Camera starting point | Architecture PDF working direction takes precedence over earlier handover wording. Posterior view is the initial single-camera candidate, with rear-oblique and lateral views evaluated during development. Freeze the actual view before holdout. |
| Timing and provenance | Use the local FFprobe decoder and original frame PTS with the exact rational stream time base. Derive integer nanoseconds without normalization to a trial or UTC clock. Reject absent or non-increasing PTS and retain irregular gaps. |
| Recording persistence | Versioned per-recording JSON with local-only output and content hash for provenance. No source path or free-form media metadata. Atomic publication refuses replacement. |
| Shared development environment | Use Python 3.11, a committed uv lock and FFmpeg from the host. Test synthetic inputs in CI. Keep future model dependencies in separate pinned runtime environments as necessary. |
