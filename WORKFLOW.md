# From a family question to an album

## Project folders

| Folder | Contents |
|---|---|
| 01_Tree | Unaltered GEDCOM copy. Each change requires the owner’s approval |
| 02_People | Private profiles by ID, name variants, biographies and links to claims |
| 03_Families | One working folder per branch or range, with a journal, proposed CSV rows and handoff packets |
| 04_Photos/originals | Original images. Keep enlargements as separate copies |
| 05_Documents | Checked sources, with PDFs in archive-books |
| 06_Research | Shared tables and search-log for decisions, gaps and revision history |
| 07_Archives | Requests, download queue and retrieval log |
| 08_Interviews | Consent, recordings, timestamped transcripts and terms of use |
| 09_Backups | Short-term local copies before changes |
| 10_Inbox | Incoming originals. Preserve filenames, provenance, authors and receipt dates |
| 11_Publications | Local album |
| 12_Tools | Your additional tools. Run the core commands from the project root |
| wiki | Optional index.md, people/ID.md, families/KEY.md and log.md with relative links |

## First research cycle

1. The coordinator records the question, scope, researcher and available keys in `assignments.csv`. Create the branch with `python kit.py branch north` if it does not exist. Preserve the material in `10_Inbox` and make a working copy in `05_Documents`. Compare sizes and SHA-256 checksums. Use `Get-FileHash -Algorithm SHA256 "05_Documents/letter.txt"` in PowerShell or `shasum -a 256 05_Documents/letter.txt` on macOS.
2. The researcher claims the branch with `python kit.py take north ira` and follows the [journal template and seven checks](METHOD.md). Prefix new IDs with the branch key, such as `north-M001`. Reuse established IDs for known people. Enter proposals only in the branch CSVs. For changes to an existing row, record the old and proposed values in the journal. Run `python kit.py submit north ira`, share the packet path and run `python kit.py release north ira` after verification.
3. The coordinator [receives the packet](TEAM.md) and arranges an independent reading. Add people and register keys first, then mentions, claims, evidence, open questions and requests. Preserve the previous version and reason for each change in the journal. Run `python kit.py audit`. If it fails, check the source, make corrections and rerun. Identify who will follow up on each new request.
4. The downloader obtains specific approval for a publicly available register. After retrieval, the coordinator checks the file, marks it `received` and assigns a range. Return to step 2.
5. With consent to show the material, the coordinator sets `show` to `yes` separately for people and claims. The presenter runs `python kit.py show` and checks the result offline. Regenerate after every change. If the audit stops, the last album may be out of date.

## Filling in the tables

Use UTF-8 with a BOM and a semicolon delimiter. Keep headers unchanged. Import columns as text to preserve leading zeros, approximate dates and quotations. Never execute formulas from untrusted CSV files. For examples, create Demo and open the tables in a text editor.

- **people** · Use `id`, `name` and `bio` for the approved profile. A blank `show` or `no` hides the person. If the name is unknown, describe the person using the source. Never guess a surname.
- **mentions** · Give each mention an `id`, a shared `event` key, a `person` ID, a `role`, the `original` spelling and a `normalized` form. Use `source` for a path from the project root to the available copy, using forward slashes. Give the exact position in `locator` and the excerpt in `quote`. Use `origin` for the original source group. Copies share a key. Leave it blank if unknown. Assess `reading`, `identity` and `kinship` separately. Use `reader` and `checked` for the researcher and ISO date. Write “unknown” for missing details. Add the archival reference, calendar, URL, author and scope to the journal using the [template](METHOD.md).
- **claims** · Supply `id`, `person`, event `date` as text, `text` for one statement and `status` from `confirmed`, `working`, `hypothesis`, `disputed` or `rejected`. Use `parent` for one adult linked to the child. Record the role in [relationships.csv](RELATIONSHIPS.md). Specify the relationship type in `text`. The diagram shows only confirmed links with permission for both people and the claim. Prepare a source `caption` safe to display for `show=yes`. Dates may be blank. Rejected hypotheses stay private.
- **evidence** · Use exact keys for `claim` and `mention`. Set `stance` to `support`, `oppose` or `context`. Explain the reasoning in the journal. Mark the claim `disputed` while considering contrary evidence. If you dismiss an objection, retain its history and explain any change to its role. Counting origins cannot establish truth.
- **review** · Record the question’s `id`, `mention`, `question`, `options`, `consequence` and `status=open`. Only after a human responds, fill in `reviewer`, `date` and `decision` and set the status to `closed`. Keep links to the full image and enlargement in the journal.
- **assignments** · Record `branch`, `owner`, source `key`, range in `scope`, `status` and where to `resume`. A source supplied directly may have a key outside the download queue.
- **requests** · Include request `id`, `branch`, register `key`, `person`, `place`, `period`, `event`, `reason` and the `target` to check. Give a new register without a reference a unique temporary key. Pass details to the coordinator in the journal. Two branches can refer to the same register key.
- **queue** · One row per register. Use Latin letters, digits, hyphens or underscores for `key`. Give the full reference including the institution in `archive_ref`, or enter `Reference pending`. Use `page` for the catalog page, `url` for the direct HTTPS PDF link and `sha256` for a checksum from a trusted source if available. The status values `clarify`, `pending`, `approved`, `received` and `hold` mean details needed, awaiting approval, authorized, obtained and paused.

The `audit` command checks the central tables, structure, keys, local paths, relationships, parentage cycles, origin groups and some display rules. It cannot read a scan, establish identity or verify consent, coverage or actual source independence. Compare versions using the journal.

## Requesting a PDF

Check the archival reference, place name, years, URL, previous keys, both drives if applicable, checksums, active packets and prior reviews. If the file exists, assign specific pages for review. If only a description is available, keep the status at `clarify`. Before setting `approved`, the coordinator checks access terms and a direct link free of tokens. Substitute the actual domain for the example below.

~~~sh
python kit.py fetch K7 archive.example.org
~~~

Each call retrieves one PDF up to 512 MiB from an exact public HTTPS address without following redirects. URL-encode non-ASCII characters. Check `fetch.jsonl`, size, SHA-256, title page and the first and last images. Checking the file signature and end marker cannot establish completeness or safety. After HTTP 429, wait until `retry_at` (Unix time, UTC). Do not remove `fetch.lock` or `.part` while a process is active. After verifying that the process stopped, the coordinator moves leftovers into a protected archive and documents the retry. Downloads do not resume automatically.

## Prompts to paste into a session

Replace the example values. Give each agent the rules and project root.

**Main session**

> Act as coordinator. Check assignments and keys. Assign two separate family agents to register K7, one for north, P1, PDF pages 1–8 and the other for south, P4, PDF pages 9–16. Compare their requests and prepare one queue without duplicates. Do not start downloading before approval. Ask reviewer for an independent reading before accepting the work. Show me the discrepancies and where to resume.

**One branch**

> You are the family agent for ira, branch north. Determine whether P1 in the entry is the person in the letter. Compare relatives and locations. Read only the assigned pages. Record every participant, uncertainty and follow-up request, including the archival reference, catalog page and direct URL if verified. Submit a packet.

**Retrieval**

> You are the downloader. Check assigned register K7 and the domain approved in my instructions. If the file exists, return its details. Otherwise, make one authorized request. Report the checksum or the reason for pausing.

**Presentation**

> You are the presenter. Use only approved people and claims. Check visible fields, generate a local album and test navigation from a child to the parents. Check that hypotheses are labeled and that the HTML itself contains no restricted information. Do not publish.

Review [relationship types and working hypotheses](RELATIONSHIPS.md), [source hashes and dependencies](PROVENANCE.md) and [approved image excerpts](EXCERPTS.md). For an existing 1.5 workspace, use the [upgrade rehearsal and rollback guide](UPGRADE.md) before switching tools.

Offer to preview Archive and Generations using the theme switch in demo.html. Ask which theme should open first when presenting an album. Use Archive by default. For Generations run python -B -X utf8 kit.py show --theme generations instead of the default show command. Verify the final album in both themes.
