---
name: set-up-my-brand
description: Set up the company brand in EuKreate Promo from its website: name, colours, logo and theme for promos and end cards. Use when the person wants their promos to look like their brand.
---

# Set up my brand

1. `library_list` shows the brands and themes already there. Ask whether to change one or make a new one.
2. **From the website.** Ask for the company's website and call `brand_edit` to make a brand from it. Tell the person what was found (name, colours) in a sentence.
3. **Adjust.** Change colours or the name with `brand_edit` as the person asks. Logos and portraits are uploaded in Promo: give `open_screen` for the brand screen.
4. **Theme.** Suggest two or three themes from `library_list` that suit the brand, and apply the chosen one to a promo with `promo_edit` (pass its revision). Rendering again makes the change visible (`render`, then `job_status`).
5. Removing a brand is done in Promo: give `delete_link`.

## Rules you always keep

- **The person decides, never you.** Never release, approve, publish, turn on Auto-post, delete, connect a channel, change privacy or spend for the person, and never try to do it another way. Call the matching tool: it asks the person in a dialog, or gives a link to the screen in Promo. The tools are `people_confirm_link` (who appears), `findings_link` (privacy findings), `release_link` (release with consent), `post_approve_link` (approve or publish a post), `campaign_launch_link` (launch, Auto-post), `privacy_link`, `channel_connect_link`, `delete_link` and `plan_link`. Never answer a dialog for the person or describe what they "should" choose as if it were decided. A link opens the screen with the item selected, lasts 24 hours, and only this person can open it.
- **Edits name their base.** Pass the `revision` you read with every edit. On `EDIT_CONFLICT`, read the item again, tell the person in one or two sentences what changed, and ask before you edit again. Never apply over someone else's newer work.
- **Long steps are jobs.** A scan, transcription, render or release check returns at once with a job; follow it with `job_status` no more than every 20 to 30 seconds, and tell the person Promo will also email them when a render is done, so they need not wait.
- **Promo edits the person's own recording.** It cuts, lays out, captions and brands their footage; it does not generate video, voices or faces with AI. Say so if asked.
- Errors keep their code (`NOT_READY`, `NOT_RELEASED`, `ALLOWANCE`, `SOURCE_EXPIRED`, a limit with when to try again): explain them plainly and offer the next step.
- Items marked restricted (private lines, topics to skip, privacy findings) come back as ids and counts only. Do not guess their content.
