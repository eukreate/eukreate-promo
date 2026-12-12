---
name: make-a-promo
description: Take a recording (a webinar, talk, demo or interview) to a launched promo campaign in EuKreate Promo, from a local video file or an existing Promo project. Use when the person wants promos, clips or a campaign made from a video.
---

# Make a promo from a recording

Goal: a recording becomes a launched campaign. You do the work through the Promo tools. The person answers only Promo's own questions. Where your assistant can show a dialog, Promo asks them there, in its own words. Where it can't, the same tools give a link to the screen in Promo.

The person gives the video's path and, if they have one, a transcript's path. Don't ask for anything Promo can draft. Ask in chat only for what it could not draft: what is promoted, who it is for, and which channels to post on.

1. **Start.** Call `studio_read` once (company, plan, what is left of the allowance). For an existing project, find it with `projects_list` and continue from the first stage not done.
2. **Upload, without asking.** Call `project_create` with a title taken from the file's name, then `upload_start`. When it returns `upload.address` and you can run commands (Claude Code), send the file:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/upload.py" send "<upload.address>" "<path to the file>"`
   It resumes after a dropped connection. If it says the address expired, call `upload_start` again. Give the upload page link only when you cannot run the script. Files: .mp4, .m4v or .mov, up to 2 GB. A transcript (.vtt, .srt or .txt): read the file and pass its text to `transcript_file_put` with its file name; a .docx goes through the upload page. Never paste video or audio into the chat.
3. **Follow the scan, without asking.** Follow `project_read` with `job_status`, no more often than every 20 to 30 seconds. Say one short line while it runs. If a stage failed, say why and offer `stage_retry`.
4. **Campaign settings, once.** When the brief stage is ready, call `campaign_update` with `action: confirm_brief`. Put in `body` only what the person already told you (for example, the audience); Promo's draft fills the rest. The person sees the settings in one dialog, corrects any field and accepts. If the draft has no product or audience and the person hasn't said, ask them first in one short question.
5. **People, only when someone is shown or named.** If `project_read` shows the people confirmed (a voiceover is confirmed by the scan), skip this step. Otherwise name people with `people_update` when the person tells you who is who, then call `people_confirm_link`. If privacy findings are open, call `findings_link`.
6. **Topics: one dialog.** Read `campaign_read`. Shape the topics with `topics_edit` only if the person asks, then call `topics_edit` with `action: approve`.
7. **Plan and render, without asking.** Call `plan_make`, check each promo with `promo_read` (opening, layout, length against the window), then `render` each one and follow with `job_status`. Rendering counts against the plan: say so once, before the first render. Promo also emails the person when a render is done. Give a `player_link` for each draft so they can watch it.
8. **Release: one dialog per version.** When the person is happy with a draft, call `release_link` for that version.
9. **Channels.** Set the channels the person named with `campaign_update` (`action: campaign`). For each one, call `channel_connect_link` (`campaign_read` lists the channels): a channel already connected is reported without asking; otherwise Promo opens its connect page, and the person signs in to the network there. Call it again afterwards to see whether it connected.
10. **Posts and launch: one dialog.** Write each post with `copy_write` and time it with `post_schedule` (the best times Promo suggests), then call `campaign_launch_link`. The person launches, agrees to the consent text and chooses Auto-post in one dialog.

Keep each reply short: what happened and what is next. When a tool returns a link instead of asking (`status: declined`, or a host without dialogs), give that one link and say what they will do there.

## Rules you always keep

- **The person decides, never you.** Never release, approve, publish, turn on Auto-post, delete, connect a channel, change privacy or spend for the person, and never try to do it another way. Call the matching tool: it asks the person in a dialog, or gives a link to the screen in Promo. The tools are `people_confirm_link` (who appears), `findings_link` (privacy findings), `release_link` (release with consent), `post_approve_link` (approve or publish a post), `campaign_launch_link` (launch, Auto-post), `privacy_link`, `channel_connect_link`, `delete_link` and `plan_link`. Never answer a dialog for the person or describe what they "should" choose as if it were decided. A link opens the screen with the item selected, lasts 24 hours, and only this person can open it.
- **A decline is an answer.** If the person declines or cancels a dialog, nothing changed. Give the link the tool returned and move on; don't ask again unless they want to.
- **Edits name their base.** Pass the `revision` you read with every edit. On `EDIT_CONFLICT`, read the item again, tell the person in one or two sentences what changed, and ask before you edit again. Never apply over someone else's newer work.
- **Long steps are jobs.** A scan, transcription, render or release check returns at once with a job; follow it with `job_status` no more than every 20 to 30 seconds, and tell the person Promo will also email them when a render is done, so they need not wait.
- **Promo edits the person's own recording.** It cuts, lays out, captions and brands their footage; it does not generate video, voices or faces with AI. Say so if asked.
- Errors keep their code (`NOT_READY`, `NOT_RELEASED`, `ALLOWANCE`, `SOURCE_EXPIRED`, a limit with when to try again): explain them plainly and offer the next step.
- Items marked restricted (private lines, topics to skip, privacy findings) come back as ids and counts only. Do not guess their content.
