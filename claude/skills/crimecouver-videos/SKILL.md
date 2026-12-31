---
name: crimecouver-videos
description: Refresh the Crimecouver trailer and let's play from the game as it is now - film every take off-screen, cut both, look at them, put them on the website. Use for /crimecouver-videos, "refresh the trailer", "recut the let's play", "new trailer", "update the videos", or after a major Crimecouver release.
---

# /crimecouver-videos

One command does the work, in `~/Documents/Code/crimecouver`. Run it after a release, never on a half-finished build.

1. `tools/videos.sh` in the background (or `tools/videos.sh trailer`, `tools/videos.sh letsplay`). It films what this version is missing, about two hours for everything, waits while Joshua is playing, and picks up where it stopped if it's run again.
2. Look at both sheets it names, then watch the cut at every shot. The shots sit a fixed time after something that happened, so a change to the game can move them. Check that every hero appears (Joshua, Ben, Dad, Sarah), whoever is talking is who the caption says, nobody stands inside anything, and the picture matches the words.
3. Fix a bad shot by moving its offset: the ACT lists in `tools/make_trailer.py`, or `shots` in `tools/guide/script.json` (`tools/guide/cut.py FOOTAGE --marks` lists what happened when). Run `tools/videos.sh` again; it only cuts.
4. `tools/videos.sh ship` puts both on the site. Commit `site/`, open a pull request, merge. Play both on crimecouver.jaybulb.com.
5. Send Joshua the two files.

House rules for the picture: quiet captions, never big impact words. Nothing filmed at the real house. No real person's voice unless they recorded it for this (`tools/guide/voice-real/`).
