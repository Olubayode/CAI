# CAI Gait AI

Research software for markerless gait assessment and supervised personalized retraining in chronic ankle instability (CAI). The initial biomechanical outcome under study is whole-shoe inversion/eversion relative to the shank at initial contact. The planned research comparison covers RTMPose WholeBody 2D, RTMW3D or an alternative for inferred monocular 3D, and calibrated reconstruction from two or more cameras. MediaPipe is a baseline comparator. Texas State University validation is planned against Vicon, Bertec and MotionMonitor.

The repository is public under [Apache 2.0](LICENSE). See the [architecture](docs/TECHNOLOGY_ARCHITECTURE.md), [initial audit](docs/INITIAL_AUDIT.md), and [implementation roadmap](docs/IMPLEMENTATION_PLAN.md).

## Set up Cloud and local development

1. Install Git, Python 3.11 and [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.13.9. If you already have uv, `uv python install 3.11` can install the interpreter. The Python package lock covers Cloud and local development.
2. Install [FFmpeg](https://ffmpeg.org/download.html) with both `ffmpeg` and `ffprobe` on your PATH. For example, use `sudo apt-get install ffmpeg` on Ubuntu or `brew install ffmpeg` on macOS. On Windows, install a build linked on the FFmpeg download page and add its `bin` folder to PATH. Check the installation with `ffmpeg -version` and `ffprobe -version`.
3. From the checkout root, run the same commands used for the Cloud and CI test suite.

   ```sh
   python scripts/check_public_tree.py
   uv sync --locked --extra test --python 3.11
   uv run --locked --extra test --python 3.11 python -m pytest
   ```

Setup downloads Python packages. Once installed, use `uv run --offline --locked --extra test --python 3.11` for local commands. M1 uses the CPU and needs no model runtime or weights. Future pose adapters will pin their own runtime and document hardware requirements, GPU selection and CPU fallback in the shared repository.

## Ingest a synthetic recording

Use an existing writable folder outside the checkout. These commands create a synthetic video, then write a new manifest alongside it.

```sh
ffmpeg -f lavfi -i "color=s=64x48:r=30" -frames:v 5 -c:v mpeg4 /path/to/scratch/synthetic.mp4
uv run --offline --locked --extra test --python 3.11 cai ingest --trial SYNTH01 --camera A --video /path/to/scratch/synthetic.mp4 --output /path/to/scratch/synthetic.cai-recording.json
```

On Windows, substitute a path such as `C:/CAI-scratch/synthetic.mp4`. See the [recording schema](docs/DATA_SCHEMA.md) for supported inputs, timestamp semantics, and failure behavior.

## Data handling

Use synthetic media in Cloud and CI. Keep participant recordings, derived manifests, lab exports, credentials and unpublished materials outside the public checkout and in authorized local storage. Use opaque study identifiers with no personal information. Before pushing, run `python scripts/check_public_tree.py` and review the staged diff locally. The path check covers ignored file types and local artifact directories. Approval of file contents and sharing permissions remains a manual check.
