---
name: summarize-books
description: Turn a PDF, or page photos, of a book Joshua owns into chapter summaries in his Kernel account. Use for "/summarize-books <Book>", "import the book", "summarize the book", or any book folder under iCloud Documents/Misc/Books.
---

# Import a book

A PDF is the easy way in. Page photos work too, for library books with no PDF (Joshua scanned 634 on 2026-12-13). Books live in `~/Library/Mobile Documents/com~apple~CloudDocs/Documents/Misc/Books/<Book>/`, as one PDF or as a folder of photos per chapter.

Two routes, same result:
- **In the app.** Kernel's Add a book (iPhone, iPad, Mac, web) imports a PDF or EPUB and summarizes each chapter through `/api/summarize` by default. Scanned PDFs are read on the device in the apps. This is the route for every user, and the easy one for Joshua too.
- **From here** (long books, or when the app route fails): the steps below.

## Output is always a summary

Every book gets a summary in Claude's own words. No word-for-word transcription. `#` per chapter, 3 to 6 short headed key ideas, then a "Takeaways" list. Plain English, no em dashes, no quotes over 10 words, no copied code listings. Figures become one bracketed line, e.g. `[Figure 4.2: request flow through the cache]`.

## Steps

0. **Organize the folders first** (Joshua, 2026-12-13). Move every book out of `Organize/` up to the top level, one folder per book, named by its title with no trailing space. Use `mv -n`, never overwrite, then remove the empty `Organize/`. Do this before looking for work, or new books get missed.
1. **Given a link, a file or a list?** A file: copy it into the book's folder and go to step 2. A link: save it there only if it is a free source named below, or a book Joshua says he owns. A list of titles, or "find the missing ones" (`kernel/docs/summary-gaps.md`): run the check below for each and answer with one line per book, found or not.
   **No PDF yet?** Check legit free sources and tell Joshua if one exists: Open Library / Internet Archive borrow, Project Gutenberg and Standard Ebooks, the author's or publisher's site (No Starch, O'Reilly, Manning sell DRM-free PDFs; OpenStax and arXiv are free). Never search for, fetch or link pirate copies or shadow libraries. Joshua supplies the PDF; where it came from is his call.
2. **Text layer?** `pdffonts book.pdf | sed -n 3p` prints a font row only if there is text. An image-only PDF: import it in the iPhone or Mac app (on-device OCR), or turn it into pages with `pdftoppm -r 150 -jpeg` and run `ocr.sh` on that folder.
3. **Split by chapter, locally.** Read the contents (`pdftotext -f 5 -l 12 book.pdf -`), find where chapter 1 starts for the offset, then `pdftotext -f <start> -l <end> book.pdf <scratch>/chN.txt` per chapter. Zero tokens so far.
4. **Summarize one chapter file at a time** into `~/Documents/Code/kernel/summaries/<book-slug>.md`, appending after each so nothing piles up in context. Long books go to one Haiku subagent with this exact brief.
5. **Import** from `~/Documents/Code/kernel`: `python3 scripts/import-summaries.py --service <book-slug>` and check the uploaded byte count. That writes Joshua's private rows only. Never run `sync-summaries.sh` on a PDF-sourced book.
6. Add or refresh the book's line in the Books `CLAUDE.md`. Keep the PDF in iCloud Books; never copy it into a repo or upload it anywhere else.

## Photos, when there is no PDF

PDF first. Photos are the fallback for a book with no PDF (Joshua, 2026-11-16). If a folder has the PDF, its photos are not read: once the PDF opens and has every page, move that book's HEIC scans to the Trash (`trash`, or Finder), never `rm`.

1. OCR everything in one go, before summarizing anything: `sh ocr.sh "<Books folder>" <scratch>/ocr`. It uses Apple's Vision on this Mac, costs no tokens, finds the right rotation, skips pages already done, and ends with a list of weak pages. Never read page photos one by one as images, and never go back to tesseract, which garbles curved pages.
2. Open only the weak pages as images (`sips -Z 1400 -s format jpeg`). Blank pages and part openers are normal there.
3. Join and check: `python3 join.py <scratch>/ocr <scratch>/ch` writes one text file per chapter and prints the page numbers it found. They should run on without a gap. `?` only means the number was not read, so check the text there. Tell Joshua about any gap straight away, while he still has the book.
4. Summarize only the chapters the slug file does not have yet, and append them.
5. Delete a chapter's photos only after its summary is imported and the byte count checks out. Then remove the empty folders.

## Find the work

Photos first: any chapter folder that still holds photos is work, even if the book already has a slug file. List them with:

```sh
find . -type f \( -iname '*.heic' -o -iname '*.jp*g' -o -iname '*.png' \) -exec dirname {} \; | sort | uniq -c
```

Then walk every folder with a PDF. A PDF book is done when `~/Documents/Code/kernel/summaries/<book-slug>.md` exists (or the folder has a `summary.md` / `<book-slug>-summary.md`). Image-only `chapter.pdf` files from the old flow already have their `summary.md`; skip them. Everything else with a text layer is work.

```sh
find . -iname '*.pdf' | while read -r f; do echo "$(pdffonts "$f" | sed -n 3p | wc -l) $f"; done
```

Split by outline with qpdf when the PDF has one (`qpdf --json --json-key=outlines`, the chapter is the level under each "Part"), else by the contents page.

## Report

Headless. One line: chapters done, chapters missing, pages never scanned or unreadable, import result.
