# Verified Commands (run on this VPS, no GPU)

## Verified Commands (run on this VPS, no GPU)

```bash
# 1. Confirm the npm CLI exists and its version/licenses (no install)
npm view hyperframes version description license bin      # -> 0.10.23, Apache-2.0

# 2. Install the node CLI into scratch (never global)
mkdir -p /tmp/uji-video && cd /tmp/uji-video && npm init -y >/dev/null
npm install hyperframes --no-audit --no-fund               # -> added 76 packages

# 3. Environment check
npx hyperframes doctor                                      # -> required checks passed

# 4. Validate a composition before rendering
npx hyperframes lint .                                      # -> 0 errors, 0 warnings

# 5. Render locally, reusing system Chrome, then PROVE the output
cd /tmp/uji-video
HYPERFRAMES_BROWSER_PATH=/opt/google/chrome/chrome \
PUPPETEER_EXECUTABLE_PATH=/opt/google/chrome/chrome \
  npx hyperframes render -o out.mp4                         # -> out.mp4, 2.0s, 5.4s render
ffprobe -v error -show_entries format=duration \
  -show_entries stream=codec_name,width,height,nb_frames \
  -of default=noprint_wrappers=1 out.mp4                    # -> 1280x720 h264 nb_frames=60

# OpenMontage offline contract check
cd /root/repo-killer/OpenMontageInc_OpenMontage
/tmp/om-venv/bin/python -m pytest -q \
  tests/contracts/test_pipeline_catalog.py \
  tests/contracts/test_pipeline_manifest_categories.py \
  tests/contracts/test_agent_instruction_integrity.py \
  tests/contracts/test_skill_reference_paths.py \
  tests/contracts/test_utf8_file_io.py \
  tests/contracts/test_phase0_contracts.py \
  tests/contracts/test_agent_skill_pointers.py              # -> 328 passed in 2.27s
```

