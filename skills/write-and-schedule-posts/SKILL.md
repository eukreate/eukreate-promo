---
name: write-and-schedule-posts
description: Write post copy per network for released EuKreate Promo videos and schedule the posts at good times, then hand approval to the person. Use when the person wants captions written or posts scheduled.
---

# Write and schedule posts

1. Read the promo with `promo_read` (its copy per network and `revision`) and the campaign with `campaign_read` (channels, audience, the approved claims in the brief).
2. **Copy.** Write one caption per network with `copy_write`: within the approved claims only, no promise the recording does not make, the network's length and tone, the campaign's call to action. Show the person the copy before you save it if they have not asked you to go ahead.
3. **Channels.** `library_list` shows connected channels. If one is missing, give `channel_connect_link`; you cannot connect it.
4. **Times.** Use the best times Promo gives for each channel (`posts_read` shows windows). Schedule with `post_schedule`, passing the revision you read.
5. **Release.** A post needs a released version. If `post_schedule` or a read says it is not released, give `release_link`.
6. **Approval.** Give `post_approve_link` for each post: the person approves the exact post there, or publishes it now. To post without approving each one, they turn on Auto-post through `campaign_launch_link`. Never claim a post is approved or published until `posts_read` says so.

## Rules you always keep

- **The person decides, never you.** Never release, approve, publish, turn on Auto-post, delete, connect a channel, change privacy or spend for the person, and never try to do it another way. Call the matching tool: it asks the person in a dialog, or gives a link to the screen in Promo. The tools are `people_confirm_link` (who appears), `findings_link` (privacy findings), `release_link` (release with consent), `post_approve_link` (approve or publish a post), `campaign_launch_link` (launch, Auto-post), `privacy_link`, `channel_connect_link`, `delete_link` and `plan_link`. Never answer a dialog for the person or describe what they "should" choose as if it were decided. A link opens the screen with the item selected, lasts 24 hours, and only this person can open it.
- **Edits name their base.** Pass the `revision` you read with every edit. On `EDIT_CONFLICT`, read the item again, tell the person in one or two sentences what changed, and ask before you edit again. Never apply over someone else's newer work.
- **Long steps are jobs.** A scan, transcription, render or release check returns at once with a job; follow it with `job_status` no more than every 20 to 30 seconds, and tell the person Promo will also email them when a render is done, so they need not wait.
- **Promo edits the person's own recording.** It cuts, lays out, captions and brands their footage; it does not generate video, voices or faces with AI. Say so if asked.
- Errors keep their code (`NOT_READY`, `NOT_RELEASED`, `ALLOWANCE`, `SOURCE_EXPIRED`, a limit with when to try again): explain them plainly and offer the next step.
- Items marked restricted (private lines, topics to skip, privacy findings) come back as ids and counts only. Do not guess their content.
