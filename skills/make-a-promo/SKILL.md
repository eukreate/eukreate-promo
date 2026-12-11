---
name: make-a-promo
description: Take a recording (a webinar, talk, demo or interview) to released promos in EuKreate Promo. Use when the person wants promos, clips or a campaign made from a video file or an existing Promo project.
---

# Make a promo from a recording

Goal: a recording becomes promos the person can release. You do the work through the Promo tools; the person confirms people and releases in Promo.

1. **Start.** Call `studio_read` to see the company, plan and what is left of the allowance. Ask what the promos are for (the product or message, the audience, the channels) if the person has not said.
2. **The project.** For a new recording call `project_create` with a title and the campaign settings you know. For an existing one, find it with `projects_list`.
3. **Upload.** Call `upload_start`. Always give the person the upload page link it returns. If it also returns `upload.address` and you can run commands (Claude Code), send the file with the plugin's script:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/upload.py" send "<upload.address>" "<path to the file>"`
   It resumes after a dropped connection; if it says the address expired, call `upload_start` again for a new one. Files: .mp4, .m4v or .mov, up to 2 GB. A transcript file the person already has goes in `transcript_file_put`. Never paste video or audio into the chat.
4. **Follow the scan.** `project_read` shows each stage (probe, transcript, people, brief, privacy). Follow it with `job_status`. If a stage failed, say why and offer `stage_retry`.
5. **People.** Read `project_read`'s people. Name and title them with `people_update` when the person tells you who is who. Then give `people_confirm_link` so the person confirms who appears and how; nothing is released before they do. If there are privacy findings, give `findings_link`.
6. **Campaign settings.** Set the brief with `campaign_update` (audience, goal, channels, call to action). Read `campaign_read` and show the topics with their purpose; shape them with `topics_edit` as the person asks.
7. **Plan and render.** `plan_make` creates the promos (and the full episode if wanted). Check each with `promo_read` (opening, layout, length against the window). Rendering counts against the plan: say so, then `render` and follow with `job_status`.
8. **Watch and release.** `player_link` lets the person watch a draft (marked "Draft"). When they are happy, give `release_link` for each version to release. After they release, `download_link` gives the ZIP (15 minutes, one use). In Claude Code, save it to a folder the person names:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/upload.py" download "<download link>" "<folder>"`
   It never overwrites a file. To post instead, continue with the `write-and-schedule-posts` skill.

Keep each reply short: what happened, what is next, and the one link the person needs.

## Rules you always keep

- **The person acts in Promo, not you.** Never release, approve, publish, turn on Auto-post, delete, connect a channel, change privacy or spend for the person, and never try to do it another way. Give them the link from the matching tool and say what they will do there: `people_confirm_link` (who appears), `findings_link` (privacy findings), `release_link` (release with consent), `post_approve_link` (approve or publish a post), `campaign_launch_link` (launch, Auto-post), `privacy_link`, `channel_connect_link`, `delete_link`, `plan_link`. Each link opens the screen with the item selected and lasts 24 hours; only this person can open it.
- **Edits name their base.** Pass the `revision` you read with every edit. On `EDIT_CONFLICT`, read the item again, tell the person in one or two sentences what changed, and ask before you edit again. Never apply over someone else's newer work.
- **Long steps are jobs.** A scan, transcription, render or release check returns at once with a job; follow it with `job_status` no more than every 20 to 30 seconds, and tell the person Promo will also email them when a render is done, so they need not wait.
- **Promo edits the person's own recording.** It cuts, lays out, captions and brands their footage; it does not generate video, voices or faces with AI. Say so if asked.
- Errors keep their code (`NOT_READY`, `NOT_RELEASED`, `ALLOWANCE`, `SOURCE_EXPIRED`, a limit with when to try again): explain them plainly and offer the next step.
- Items marked restricted (private lines, topics to skip, privacy findings) come back as ids and counts only. Do not guess their content.
