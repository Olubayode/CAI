# Data schema

## M1 recording manifest, version 1

One local JSON document per video stream, identified by `trial_id` and `camera_id`. Reuse the trial ID to group recordings of the same trial. Both identifiers are opaque, caller supplied and limited to 1–64 ASCII letters, digits, underscores or hyphens, starting with a letter or digit. Keep their identity mapping in controlled local storage.

| Field | Contract |
| --- | --- |
| `schema_version` | Integer `1`. Readers should reject unknown versions. |
| `trial_id`, `camera_id` | Opaque identifiers for this recording. |
| `source.sha256`, `source.size_bytes` | SHA-256 of the original file bytes and byte size. Keep any mapping to a source path separately. |
| `video.stream_index`, `video.codec` | FFprobe stream index and codec name. |
| `video.width`, `video.height` | Decoded image dimensions in pixels before any display rotation. |
| `video.time_base.numerator`, `video.time_base.denominator` | Exact positive rational number of seconds per stream tick. |
| `video.display_rotation_degrees` | FFmpeg display-matrix rotation in degrees, or null if absent. Pixels remain in the stored orientation during indexing. |
| `provenance.probe`, `provenance.probe_version` | Backend name and version. |
| `frames[]` | Decoded presentation order. Each row has a zero-based `frame_index`, original integer stream `pts`, and integer `pts_ns`. |

`pts_ns = floor(pts × numerator × 1,000,000,000 / denominator)`. The raw tick and rational time base preserve precision. The native time origin is retained, including nonzero and negative times when emitted by the demuxer. FFmpeg demuxing may apply container edit lists. These timestamps belong to the media presentation clock. A future clock map will align recordings or laboratory instruments to a common timebase.

The M1 command indexes self-contained MP4/MOV files with exactly one ordinary video stream through a local FFprobe executable. Midstream dimension changes are outside the v1 contract. Missing, duplicate or decreasing frame PTS, unreadable or unsupported video, and decode failures cause ingestion to fail. Unequal spacing and timestamp gaps remain in the output. For time bases finer than a nanosecond, use the original ticks to order frames that quantize to the same nanosecond. The index records decoded frames and cannot determine whether the camera dropped frames before encoding. Ingestion does not create a new video or transform pixels. The frame index is held in memory and is currently intended for short research clips.

Write manifests to new files ending in `.cai-recording.json` in existing directories on a filesystem supporting hard links. The complete JSON is published atomically. Existing output files are preserved, and input bytes are opened only for reading. Raw paths, names and free-form container metadata are excluded. Treat manifest identifiers and recording hashes as study metadata and store outputs locally.

## Future contracts

- Trial manifest with pseudonymous participant, condition, affected side, speed, footwear, recording and reference IDs, and configuration lineage.
- Frame and landmark records with image transform, validity, native and canonical landmark identifiers, coordinates, units, coordinate frame, measurement representation, confidence and observation status.
- Calibration and clock maps with intrinsics, distortion, extrinsics, units, offset, drift and residuals over a declared validity interval.
- Events, strides, metrics and comparisons with side, method, provenance, quality, release eligibility, uncertainty and condition match.

The historical data dictionary provides field definitions for comparison during later schema design.
