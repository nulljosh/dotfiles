---
name: photos-cleanup
description: Clean up the Mac Photos library. Finds duplicates and near-duplicates, spam (junk screenshots, memes, accidental shots) and sorts photos into albums (blog pictures, books, receipts). Deletes only with the user's yes. Use for /photos, "clean up my photos", "delete duplicates", "sort my photos into albums".
---

# Photos cleanup

`./photos.sh` (next to this file) is the whole tool. Works from any LLM with a shell. All paths absolute.
Output lands in `~/Library/Caches/photos-cleanup/`. First run asks for Photos access.

1. `./photos.sh scan` (`--limit 500` for a taste). Writes `scan.json`: `assets` and `groups` (first id in each group is the keeper).
2. `./photos.sh sheet OUT.jpg ID...` draws up to 30 photos, numbered in the order given. Look before judging.
   - Duplicates: sheet each group. Drop any group whose pictures differ in a way that matters (text, faces, page numbers).
   - Spam: start with `screenshot: true` and labels like document/meme/receipt. When unsure, keep.
   - Albums: pick by labels, confirm on a sheet. Ask which albums they want; offer Blog, Books, Receipts.
3. Tell the user the counts and what goes where, show the sheets, and ask.
4. After a yes, write `plan.json` and run `./photos.sh apply /abs/plan.json`:
   `{"delete": ["id"], "albums": {"Books": ["id"]}}`
   macOS shows its own delete confirmation, and deleted photos stay in Recently Deleted for 30 days.

Never delete favourites. Sheets sent to a hosted model leave the Mac; say so once before the first one.
Videos are not scanned.
