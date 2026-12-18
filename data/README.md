# Data

Documents go in `data/raw/` (`.pdf`, `.txt`, `.md`). The folder is git-ignored: the repository contains the download
script and the list of documents instead of the files, so it stays small and the source is documented.

## City of Helsinki decisions (current source)

```bash
rag-download-helsinki --urls data/helsinki-kaupunginhallitus.txt   # the pinned set the evals are written against
rag-download-helsinki --limit 40                                    # or: the 40 newest City Board decisions
rag-download-helsinki --decision-maker kaupunginvaltuusto            # another decision maker (slug from the URL)
```

- Source: the public decision pages of [paatokset.hel.fi](https://paatokset.hel.fi). The Ahjo API behind the site
  requires a key, so the script reads the pages. `robots.txt` allows them; requests are sequential with a 1 s delay.
- Each decision becomes one Markdown file: title, source URL, meeting, diary number and the sections
  (Päätös, Esittelijän perustelut, …). Attachments (PDFs) are not downloaded yet.
- The *Lisätiedot* section (officials' names, phone numbers and e-mail addresses) is dropped: answers don't need it
  (data minimisation).
- Files that already exist are skipped, so the command can be re-run.
- `helsinki-kaupunginhallitus.txt` pins the documents, because "the newest 40" changes every week and the evaluation
  questions refer to specific decisions. When you add documents, add their URLs to the list.

## Other possible sources

- **Legislation:** Finlex open data (Finnish legislation and case law).
- **Open data portal:** avoindata.fi lists many public-sector datasets.
