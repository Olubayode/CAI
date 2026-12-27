# Implementation roadmap

Each milestone has a reviewable change and an acceptance check. See the [progress tracker](PROGRESS.md) and [outstanding issues](OPEN_QUESTIONS.md).

| Milestone | Deliverable and acceptance |
| --- | --- |
| M0 | Verify repository policy, import the engineering handover, lock the core environment and pass the synthetic baseline. |
| M1 | Import local recordings with preserved frame timestamps and versioned manifests. Prove variable-rate timing, failure handling and input immutability with synthetic clips. |
| M2 | Versioned RTMPose WholeBody, RTMW3D or alternative, and MediaPipe adapters with mock contract tests and an authorized nonparticipant local smoke test. Document pinned checkpoints and CPU/GPU paths. |
| M3 | Shared geometry and segment observability, with known rotations and degenerate cases. |
| M4 | Independent video gait events, stride metrics and QC, with synthetic events and explicit withheld outputs. |
| M5 | Two-or-more-camera calibration, clock maps and triangulation, with known 3D geometry and reprojection checks. |
| M6 | Reference import and paired validation reports, starting with synthetic reference inputs. |
| M7 | Approved paired pilot and frozen participant-level holdout. |
| M8 | Baseline/cue assessment and release registry, including matched conditions and uncertainty. |
| M9 | Supervised live feedback and optional hardware when supported by evidence. |

The current CLI implements `cai ingest`. Calibration, analysis, paired validation and comparison are future entry points.
