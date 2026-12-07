---
name: jt-sync
description: Bring Joshua Tree's copies of our own apps up to date with their GitHub repos. Use for /jt-sync, /jt-sync APP, "sync the apps with GitHub", "update the old apps in Joshua Tree".
---

The OS apps are C programs in `user/`. Our repos are Swift and web, so nothing copies over by itself. What syncs is content, names, rules and look.

1. Run `drift.sh` (beside this file). It lists each app, its repo and how many commits behind the OS copy is. The count ranks them; it does not say the OS app needs all of it.
2. No app named: take the top ones where the gain is content (Coda's quotes, Patois's words), then the rest. One app at a time.
3. Read the repo's README, its data files and the last changes. Write down what a person would notice: more content, a new name, a changed rule, a new screen. Skip accounts, payments, widgets and anything that needs a browser.
4. Content comes through a generator, `tools/gen/gen_APP_deck.py`, which reads the repo's data file and writes `user/APP_deck.h` with the repo's commit in its first line. Commit the header, so CI never needs the other repo. Keep it small: every app is built into the kernel image.
5. Change the screen by hand in `user/APP.c`. Keep internal file names; change only the name people see.
6. The app must open on the Pi as well as the PC: check `user_apps` in `arch/arm64`.
7. Run that app's own check in `tools/checks/`, extended so it fails if the new content is missing. Then the repo's usual release steps. Fold several apps into one PR.

Read only in the other repos. Never change them from here.
A new app of ours that the OS does not have is `jt-app`, not this.
