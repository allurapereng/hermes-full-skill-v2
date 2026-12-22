# Installation and dependencies

## Installation and dependencies

Read [onboarding.md](references/onboarding.md) on first use, when an installation/service is missing, or before paid work. The standard published installation is:

```bash
npm install -g popost && popost install
```

Inspect the selected executable/version and reuse working tools before installing. Keep a supplied source/test build and its companion CLI; do not downgrade it to an older npm release. The installed CLI, Skill and resources must support the same capabilities. Account login, credits and all media dependencies are not prerequisites for loading the Skill or doing useful local work.

The standard npm installation keeps itself current: a newer patch or minor release is installed in the background after a command, after the package was checked against the registry (integrity and signature), and the Skill copies that already exist are refreshed with it (`popost install --existing`; an update never creates a copy); `popost update` does the same on request (`--check` only compares versions; it refuses while an editor, Studio or render of this installation is running unless `--force`). When a command's `update` field or stderr says a newer version is available, was installed, or failed to install, tell the user in one line and continue the task; run the command the line names (`popost update`, `popost install --existing`, or another package manager's command for a copy it installed) when the user agrees. After an update, restart the Agent or start a new chat only if it still shows the old Skill text. Source checkouts and supplied or pinned builds are never replaced. Details and the switches `POPOST_NO_AUTO_UPDATE=1` / `POPOST_NO_UPDATE_CHECK=1`: [onboarding.md](references/onboarding.md#updates).

Prepare only what the next operation needs: an inspiration save needs no renderer; image rendering needs its browser/fonts; video production needs FFmpeg and Chrome/Chromium (`video doctor`), not ffprobe or a mandatory Python/WhisperX stack. Resolve missing ordinary dependencies within existing preparation authorization and verify the required operation. Explain substantial downloads or system changes outside that scope. Reuse profiles, tools and compatible caches across projects and chats. Do not silently drop required speech, text or footage when a capability is missing.

