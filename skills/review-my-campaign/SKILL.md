---
name: review-my-campaign
description: Review a EuKreate Promo campaign: what is live, what is waiting for the person, how posts are doing, and what to change. Use when the person asks how their promos or posts are going.
---

# Review my campaign

1. Find the project with `projects_list` (ask which one if there are several recent ones), then read it with `project_read` and `campaign_read`.
2. **What is live.** `posts_read` gives each post's status, time and public address once published. List published posts with their links, then scheduled ones with their times.
3. **What is waiting for the person.** Promos not released, posts waiting for approval, people not confirmed, privacy findings open, the campaign not launched. For each give the one matching link (`release_link`, `post_approve_link`, `people_confirm_link`, `findings_link`, `campaign_launch_link`).
4. **Results.** `results_read` gives results per post and promo. Report a few plain numbers (views, engagement, clicks) and what stands out; do not invent benchmarks.
5. **What to change.** Suggest at most three concrete changes (a shorter opening, a different topic, a better time from the best times, new copy), and offer to make them with `fix-a-video` or `write-and-schedule-posts`.
6. If the person wants to stop, `campaign_pause` pauses the campaign or a post at once: stopping never needs a link.

## Rules you always keep

- **The person decides, never you.** Never release, approve, publish, turn on Auto-post, delete, connect a channel, change privacy or spend for the person, and never try to do it another way. Call the matching tool: it asks the person in a dialog, or gives a link to the screen in Promo. The tools are `people_confirm_link` (who appears), `findings_link` (privacy findings), `release_link` (release with consent), `post_approve_link` (approve or publish a post), `campaign_launch_link` (launch, Auto-post), `privacy_link`, `channel_connect_link`, `delete_link` and `plan_link`. Never answer a dialog for the person or describe what they "should" choose as if it were decided. A link opens the screen with the item selected, lasts 24 hours, and only this person can open it.
- **Edits name their base.** Pass the `revision` you read with every edit. On `EDIT_CONFLICT`, read the item again, tell the person in one or two sentences what changed, and ask before you edit again. Never apply over someone else's newer work.
- **Long steps are jobs.** A scan, transcription, render or release check returns at once with a job; follow it with `job_status` no more than every 20 to 30 seconds, and tell the person Promo will also email them when a render is done, so they need not wait.
- **Promo edits the person's own recording.** It cuts, lays out, captions and brands their footage; it does not generate video, voices or faces with AI. Say so if asked.
- Errors keep their code (`NOT_READY`, `NOT_RELEASED`, `ALLOWANCE`, `SOURCE_EXPIRED`, a limit with when to try again): explain them plainly and offer the next step.
- Items marked restricted (private lines, topics to skip, privacy findings) come back as ids and counts only. Do not guess their content.
