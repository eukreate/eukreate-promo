# EuKreate Promo for Claude

Use [EuKreate Promo](https://promo.eukreate.com) from Claude Code, Claude and ChatGPT. Promo
turns your own recordings (a webinar, a talk, a product demo, an interview) into a promo
campaign: it finds the topics worth sharing, cuts promos from your footage, lays out the
speakers, brands them, and schedules the posts. Your assistant does the work with you; you
keep every step that releases, publishes, deletes or spends.

Promo edits your own recording. It does not generate video, voices or faces with AI.

Promo is by invitation. You sign in with your Promo account the first time your assistant
uses it.

## Claude Code: the plugin

```
/plugin marketplace add eukreate/eukreate-promo
/plugin install eukreate-promo@eukreate-promo
```

The plugin adds:

- **Promo's server** (`https://promo.eukreate.com/mcp`). The first time it is used, Claude Code
  opens Promo's sign-in in your browser: you sign in with the code Promo emails you and allow
  the assistant. Nothing secret is stored in the plugin. Run `/mcp` to sign in again or to see
  the connection.
- **Skills:** `make-a-promo`, `review-my-campaign`, `fix-a-video`, `write-and-schedule-posts`,
  `set-up-my-brand` and `help`. Claude uses them when you ask for these things.
- **Commands:**
  - `/eukreate-promo:start [file or project] [what it is for]` starts or continues a promo from a recording;
  - `/eukreate-promo:status [project]` says where a project stands and what is waiting for you;
  - `/eukreate-promo:review [project]` reviews a campaign: what is live, its results, what to change.
- **`scripts/upload.py`**, which sends a recording from your computer to Promo and saves a
  released promo's ZIP. Claude runs it for you; it needs only Python 3.10 or later.

  ```
  python3 scripts/upload.py send <upload address> ~/Videos/webinar.mp4
  python3 scripts/upload.py download <download link> ~/Downloads/promos
  ```

  An upload address lasts an hour and resumes after a dropped connection: run the same command
  again. Recordings are .mp4, .m4v or .mov, up to 2 GB. A download link lasts 15 minutes and
  works once; the ZIP never replaces a file already in the folder.

Try: "Make promos from ~/Videos/webinar.mp4 for our new reporting feature, aimed at finance
leads, and schedule them on LinkedIn next week."

## Claude and ChatGPT: a custom connector

- **Claude** (claude.ai or the desktop app): Settings > Connectors > Add custom connector. Name
  it EuKreate Promo, URL `https://promo.eukreate.com/mcp`, then Connect and sign in to Promo.
- **ChatGPT:** in Settings, under apps and connectors, add a custom connector (this may need
  developer mode). Name it EuKreate Promo, URL `https://promo.eukreate.com/mcp`,
  authentication OAuth, then sign in to Promo.

The skills are also offered as zips for claude.ai (Settings > Capabilities > Skills). In
Claude and ChatGPT a recording is uploaded on Promo's upload page, which the assistant links.

You can see and disconnect every connected assistant in Promo, on Account > Connected
assistants. A disconnect stops its next call.

## What the assistant may and may not do

It may, as you, in your company and within your plan:

- read your projects, transcripts, campaigns, promos, posts, results and Promo's help;
- create and change projects, people's names and titles, campaign settings, topics, promos,
  the full episode, post copy, schedules, brands and channel settings, with Promo's undo and
  versions as the way back;
- start scans, transcriptions and renders (a render counts against your plan, as in the app),
  and pause a campaign or a post;
- give you a player link to watch a draft, a download link for a released promo, and an
  upload address.

It may not, ever. For each of these Promo asks you itself: in a dialog in your assistant,
where it can show one, with Promo's own words and only your
answer applied; otherwise a link to the exact screen in Promo, where you do it yourself,
signed in. Connecting a channel opens Promo's connect page, where you sign in to the network:

- confirm who appears in a video, or settle privacy findings;
- release a video (a release records your consent);
- approve or publish a post, launch a campaign, or turn on Auto-post;
- connect a channel, change privacy settings, delete anything, or change your plan.

A dialog answer is used once and recorded in Promo as confirmed in your assistant. A link
lasts 24 hours and opens only for you. Private lines, topics marked to skip and privacy
findings never leave Promo as text; no image of a frame, face or logo is ever sent to the
assistant.

## Support

support@eukreate.com, or Help in Promo.

## License

Copyright EuKreate. All rights reserved. No licence has been chosen for this plugin yet; one
will be published in this repository's `LICENSE.md`.

