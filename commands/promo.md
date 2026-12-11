---
description: Start or continue a EuKreate Promo from a recording
argument-hint: "[path to a recording, or a project name] [what the promos are for]"
---

Use the `make-a-promo` skill with the Promo tools.

What the person typed: $ARGUMENTS

- If it names a local video file (.mp4, .m4v or .mov), start a new project for it and upload it with the plugin's `scripts/upload.py send`.
- If it names an existing project, or is blank, call `projects_list` and continue the most recent unfinished project the person means (ask if it is unclear), from the first stage that is not done.
- Ask only for what is missing: what the promos are for, the audience and the channels.

Never release, approve, publish, delete, connect a channel or spend for the person: give the matching confirm-in-Promo link.
