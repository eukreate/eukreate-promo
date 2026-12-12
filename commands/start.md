---
description: Start or continue a EuKreate Promo from a recording
argument-hint: "[path to a recording] [path to its transcript] or [a project name]"
---

Use the `make-a-promo` skill with the Promo tools.

What the person typed: $ARGUMENTS

- If it names a local video file (.mp4, .m4v or .mov), start a new project for it and upload it with the plugin's `scripts/upload.py send`. If it also names a transcript (.vtt, .srt or .txt), read it and give it to `transcript_file_put`.
- If it names an existing project, or is blank, call `projects_list` and continue the most recent unfinished project the person means (ask if it is unclear), from the first stage that is not done.
- Ask in chat only for what Promo could not draft: what is promoted, who it is for, and the channels.

The person makes every decision: releasing, approving, publishing, deleting, connecting a channel and spending. The matching tool asks them in a dialog, or gives a link to the screen in Promo. Never decide for them.
