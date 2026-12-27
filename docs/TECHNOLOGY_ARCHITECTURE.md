# CAI Gait AI technology architecture

Architecture v0.2, based on the updated architecture handover. This text-only edition covers the working research design for chronic ankle instability (CAI). The original laboratory and design images remain in local reference material.

## Outcome and scope

The primary outcome is inversion/eversion at initial contact (IC), operationally the orientation of the whole shoe relative to the shank. The first condition is supervised level treadmill walking. The updated architecture proposes mean inversion over the first 10% of **stance** as a secondary endpoint because it is less sensitive to the choice of one frame. Running, overground walking, other footwear conditions and other populations need their own validation.

Texas State University laboratory practice includes a single anterior cluster mounted on a standardized shoe, a lateral shank cluster, thigh and pelvis clusters, 11-camera Vicon, a Bertec split-belt instrumented treadmill and MotionMonitor. The shoe is a rigid segment. Earlier studies using separate rearfoot or forefoot clusters measured a different construct. Basler video can provide auxiliary views. Moticon insoles have their own clock and are an optional independent stream.

The sign convention (inversion positive), static standing calibration, degrees, and a 20 N vertical force upward crossing are provisional. The exact MotionMonitor axes, sequence, units and force processing are open. The research config records unset calibration and rotation sequence. No anatomical angle, clinical threshold, or diagnostic or treatment decision follows from the current implementation.

## Shared processing architecture

| Measurement path | Input and working approach | Measurement representation |
| --- | --- | --- |
| Single-camera 2D | RTMPose WholeBody, with RTMPose-m initially and RTMPose-l as a challenger | Projected 2D angle proxy in a declared image plane |
| Single-camera 3D | RTMW3D candidate, subject to checkpoint, licensing, runtime and landmark verification | Inferred 3D in the model's declared coordinate system |
| Calibrated multi-camera 3D | Corresponding 2D landmarks from two or more overlapping calibrated views, synchronized and triangulated | Reconstructed 3D in a calibrated coordinate system |
| Baseline comparator | MediaPipe on matching frames, with a declared landmark and output representation | Image-space 2D baseline. Evaluate any inferred 3D output as a separately labeled comparator. |

The adapters normalize timestamp, side, landmark vocabulary, coordinate frame and units, confidence, missingness, validity and provenance. Preserve native landmark names and missing values. Segment orientations are optional when the inputs support them. Common quality control handles occlusion, geometry, missingness and stride usability. A shared biomechanical engine derives events, parameters and angles according to the declared representation and convention. A shared assessment and retraining layer consumes metric values, quality and uncertainty without treating the three representations as interchangeable.

For 2D, the signed projected angle requires a declared plane, left/right mapping, and an image-axis transform. A heel-to-toe line alone does not resolve shoe roll. For 3D, valid segment bases in a common frame give the relative rotation `R_shank.T @ R_shoe`. The sequence, neutral reference, left/right sign and axes must be configured before decomposition can be interpreted. Knee and ankle landmarks define a direction. Resolving shank rotation requires independent orientation information. Noncollinear shoe landmarks can define a geometric plane whose anatomical agreement still needs validation. With insufficient observability, carry the quality reason and withhold the angle. Additional shoe contours or orientation features are possible candidates.

Video event detection is independent of Bertec force. The force reference defines initial contact and toe-off under separate rules, subject to verified threshold, filtering, persistence and limb assignment. Keep raw samples and derived events separate. Stride timing, cadence and stance windows use explicit clock and event definitions. Kinetics require an appropriate reference.

## Capture, calibration and clocks

Posterior is the provisional primary phone view in the updated design. Rear-oblique is a pilot comparison for shoe visibility. An overlapping second oblique or lateral view supports the multi-camera comparison. Pilot and then freeze camera positions using development data before holdout assessment. Use a fixed tripod and lens, preserve framing of the walker and both shoes, and keep Vicon sightlines clear. The starting phone profile is 1080p at nominal 60 fps, with focus and exposure locked where available. Record actual video timing and preserve the original. The proposed treadmill protocol logs planned and actual belt speed and uses matched setup and footwear for baseline and cue bouts. Familiarization, bout length and speed draw from prior studies and require confirmation for the current pilot.

For multi-view reconstruction, calibrate intrinsics, distortion and extrinsics for the actual resolution, crop and lens. Undistort in the matching convention. Recalibrate after geometry changes. Use view overlap, ray angles and reprojection residuals to assess reconstruction quality. Wider adjustable separation or distributed cameras are later hardware options. Device interoperability, synchronization and calibration are bench-test questions.

Each stream retains its native timing. Use simultaneous start for coarse alignment, a shared observable stimulus for anchoring, and reference events to check offset and drift. Approve the synchronization approach and estimate residual error before paired validation. Clock maps are derived and versioned, and missing frames remain visible as timing gaps. Nominal fps describes the acquisition profile. It cannot substitute for frame timing or establish synchronization accuracy.

## Local-first data and execution

| Contract | Contents |
| --- | --- |
| Session or trial | Recording IDs, condition, side, speed, footwear, capture configuration, reference and clock-map links, convention version |
| Recording and frame timing | Content digest, camera ID, stream and frame order, presentation timestamps and time base, dimensions, orientation provenance, quality flags |
| Movement | Timestamped native and canonical landmarks, side, coordinates and representation, frame and units, confidence, missingness, adapter and model provenance |
| Calibration and clock maps | Intrinsics, distortion, extrinsics, revision and residuals, clock offset and drift with valid interval |
| Event and stride | Source, side, time, stance and stride IDs, quality and uncertainty |
| Derived run | Code, model weights and config identifiers, input hashes, calibration and convention versions, exports and quality summary |
| Reference export | Marker trajectories, static calibration, angle waveform, continuous force, event labels, timestamps, rates, units and MotionMonitor configuration |

Keep raw captures immutable and version derived corrections. Use the same Python source for workstation and cloud development. Recorded-video ingestion and synthetic tests run on CPU, with no required network service at runtime. Future pose adapters need reproducible model-specific environments and local device selection with CPU fallback. Core geometry, event and quality logic should stay independent of the inference runtime. Begin with a CLI, then add user interfaces and hardware adapters behind the shared contracts. Local approved storage holds sensitive media and results. Cloud and CI development use synthetic fixtures.

## Validation and assessment

Collect concurrent phone and laboratory recordings of the same strides. Compare 2D and monocular 3D separately on individual phone views and evaluate calibrated reconstruction on the synchronized views. Compare at lab-defined IC to isolate angle agreement, then at independently detected video IC for end-to-end performance. Evaluate angle bias and agreement, event timing and errors, repeatability, within-person cue response, usable-stride coverage and processing time. Report attempted strides and failure reasons. Split development and holdout by participant, account for repeated strides and check robustness to marker/strap appearance and footwear separately.

The supplied architecture proposes MAE of at most 3° for research reporting, 2° for a supervised feedback pilot and event alignment within about one 60 fps frame (16.7 ms). These are candidate preregistration gates. Their appropriateness, uncertainty and intended use must be settled before formal validation. Historical group differences and illustrative angles are background information rather than product accuracy or individual targets.

Personalized assessment uses repeated baselines and matched task, speed, footwear, side and configuration. Quantify measurement repeatability and uncertainty before deciding whether change exceeds noise. Distinguish detected change, a change that is within the measured noise, and an indeterminate result due to quality or missing evidence. The clinician sets any individual target and approves cues. Progress through offline research, paired validation and a supervised pilot before considering live feedback. Release applies per metric and tested profile.

See [implementation plan](IMPLEMENTATION_PLAN.md), [schema](DATA_SCHEMA.md), [validation protocol](VALIDATION_PROTOCOL.md) and [open questions](OPEN_QUESTIONS.md).
