# Project initialization audit

## Sources and repository baseline

The starting public `Olubayode/CAI` checkout contained the GitHub starter README, Python ignore template and Apache 2.0 license. The handover ZIP supplied the engineering instructions, stage plan, architecture and research notes, configuration, synthetic CI workflow, Python starter code and tests. The separate 18-page architecture PDF is the more recent v0.2 design reference. The local reference ZIP contains original engineering documents, visual references and photographs. Its inventory was checked separately. It stays outside the repository.

The public scope is source code, authorized engineering documentation and synthetic tests. The working engineering documentation and a text-only architecture summary are the public reference. Keep source office documents, the image-bearing PDF, photographs and the local reference ZIP outside Git. Keep the historical blueprint and protocol transcriptions with the handover as historical reference. The working architecture and research notes summarize the decisions applicable to the current build. The historical data dictionary describes fields and is a reference for future schema review. The separate historical example CSV is an aggregate treadmill-data example with unverified redistribution provenance. It is outside the public import and provides neither a configuration default nor a clinical threshold.

## Decisions needed before implementation

| Issue | Resolution for this milestone |
| --- | --- |
| Handover README requested private hosting | Follow the project owner's explicit public repository decision and retain the repository license. Limit the public import to the approved engineering scope. |
| Single-phone emphasis and capture view differ across versions | Use the three-path architecture. Use the newer posterior-first provisional capture design and evaluate rear-oblique during the pilot. Final placement is open. |
| Historical protocol and current reference describe different constructs | The current operational reference is the rigid whole shoe relative to the shank. The historical rearfoot construct and the three camera measurement representations stay separately labeled. |
| Architecture PDF uses language that implies several biomechanical conventions are implemented | The starter provides a 20 N default for a sample-level upward-crossing helper and a provisional sign setting. It has no event detector, calibrated axes, rotation decomposition or MotionMonitor import. Rotation sequence and calibration remain unset. |
| Architecture PDF proposes numeric validation gates | Preserve their proposed status. No thresholds were implemented to authorize clinical use. |
| Secondary windows differ in source examples | The architecture proposes the first 10% of stance. The historical aggregate example includes a full-stride-based window with a different definition. |
| Protocol sources differ by revision | The engineering transcription cites Known Protocol Record v1.0. The newer architecture PDF cites v1.4. Keep the earlier material historical and record open laboratory confirmations in the decision log. |

## Starter code and milestone readiness

The starter's public functions compute a signed 2D projected angle, the relative orientation of two proper 3D bases, and unfiltered sample-level upward force crossings. The original tests cover signed angles, degenerate geometry, relative rotations and the force primitive. The handover described Python 3.11 with NumPy and pytest but left installation versions open. The starter had no command-line entry point, decoder dependency, recording schema, or test media.

The working documents are sufficient to begin offline ingest. They require native frame timing, explicit units and metadata, immutable raw input, and synthetic tests. The recording schema and command need to specify how presentation timestamps are carried, how missing or invalid timing fails, how variable-rate gaps are described, and how output provenance and privacy are handled. Session metadata, synchronized camera clocks, and complete ingest-to-analysis lineage are later contracts.

## Open engineering and research requirements

- Benchmark real authorized devices locally for phone containers, edit lists, camera metadata, timing integrity and lens/crop/orientation behavior. Define formal gap semantics, hardware exposure clocks and synchronization residuals before multi-camera validation.
- Specify adapter schemas and versioned landmark mappings. Verify model or checkpoint availability, licenses, supported hardware, output semantics and foot observability. Test candidate runtimes for GPU and CPU performance before choosing deployment targets.
- Confirm the exact MotionMonitor segment names, axes, static calibration, sequence, signs and units. Confirm force thresholds, filtering, persistence, side assignment and synchronization with the laboratory. Obtain a complete approved example export for the local-only import work.
- Preregister pilot camera geometry, marker-free comparisons, sample size, repeatability and uncertainty methods, clinically actionable change, and metric-specific acceptance criteria. Formal paired validation and any clinical use require these decisions and applicable approvals.
