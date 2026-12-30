---
name: hackernews
description: Joshua's Hacker News — find or create his account, read karma and past submissions (public API, headless), and check whether a Show HN is possible yet. Joshua writes every word himself: HN bans AI-written posts, so never offer to draft one. Use for /hn, /hackernews, "show hn", "post on hacker news", "hn login", or "hn karma".
---

# /hackernews

## Account
- **nulljosh**, made 2026-11-24, karma 1 (checked 2026-12-13). Too new for Show HN.
- Lost password: the reset only works if an email was set on the account (https://news.ycombinator.com/forgot).

## Read (headless, no login)
`curl -s https://hacker-news.firebaseio.com/v0/user/<handle>.json` → karma, created, submitted ids. `…/v0/item/<id>.json` → title, score, descendants (comments). Algolia search: `https://hn.algolia.com/api/v1/search?query=<app>&tags=story`.

## Post (Show HN)
- **HN's guidelines ban generated or AI-edited text** (read 2026-12-18), in posts and comments. Joshua writes the title, first comment and replies himself. Claude only gives facts to check, links and timing; never draft or polish the wording, and don't offer to.
- Check karma first (`/v0/user/nulljosh.json`): still 1 on 2026-12-19, so Show HN is not an option yet. Don't suggest it until that changes.
- **New accounts can't post Show HN** (HN redirects to /showlim: "temporarily restricting Show HNs… get to know the community first"). Hit 2026-11-24 with Joshua's new account. Don't work around it with a plain link post. Build karma with real comments first, then retry. Check: if submit lands on /showlim, stop.
- Draft: `<app>/launch/hn.md`. The first line is the title (`Show HN: X – …`, ≤80 chars), the rest is the first comment.
- Background tab (see /reddit for the osascript line): `https://news.ycombinator.com/submitlink?u=<urlenc url>&t=<urlenc title>`. `pbcopy` the first-comment text. **Joshua clicks submit**, then pastes the comment on his own post.
- One Show HN per app, never reposted within weeks, and only for something people can try now (the web build, not just an App Store link). After posting, add `Post: <url> (date)` to hn.md and commit/push.
