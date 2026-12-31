# Which pages have actually been read?

This optional log complements the [V8 register exercise](OPERATIONS.md). The command reads only the file you specify. It makes no project changes, runs separately from `audit` and cannot inspect the images themselves.

Save the contents of the CSV block as a separate `coverage.csv` in UTF-8 with or without a BOM. The example is fictional. Run these checks from the kit folder.

~~~sh
python coverage_log.py --self-test
python coverage_log.py coverage.csv
~~~

~~~csv
id;book;copy;unit;start;end;access;method;fields;reader;date;repeat_of;reason
A1;V8;v1;pdf;197;197;open;full;all;ana;2026-01-08;;
A2;V8;v1;pdf;198;198;missing;none;none;ana;2026-01-08;;
A3;V8;v1;pdf;199;199;open;partial;brides;ana;2026-01-08;;
A4;V8;v1;pdf;200;200;open;full;all;ana;2026-01-08;;
B1;V8;v1;pdf;201;203;open;full;all;rob;2026-01-08;;
B2;V8;v1;pdf;204;204;blocked;none;none;rob;2026-01-08;;
B3;V8;v1;pdf;399;399;open;partial;index row 1;rob;2026-01-08;;
B4;V8;v1;pdf;201;201;open;partial;entry 42;ana;2026-01-09;B1;check continuation
C1;V8;v1;frame;197;197;open;ocr;names;rob;2026-01-09;;
~~~

## Interpret the results

For V8 / v1 / pdf, **5** pages were read in full (197, 200–203), **2** partly (199, 399) and **2** remain uninspected (198, 204). Within the assigned pages 197–204, that means 5 full, 1 partial and 2 gaps. One index line on PDF page 399 falls outside the assignment. Repeat B4 adds no page. Viewer frame 197 received only OCR and appears in a separate `frame` summary.

The script reports the strongest recorded coverage of each position across all attempts. In descending priority, the levels are full reading, partial inspection, OCR only and no inspection. If access later closes, earlier reading still counts. Two partial inspections never automatically constitute a full reading. Positions missing from the log do not count even as gaps. Verify the size of the volume and the assigned range separately.

## One row per consistent pass

- `id` must be unique in the file. Use `book` for the document key and `copy` for a stable label identifying the particular copy. Link the label to its path and SHA-256 in the branch journal. Assign a new label if scans are reordered. Keep totals for different copies separate.
- For `unit`, use `pdf` for one-based PDF pages, `frame` for viewer images, `folio_r` for folio fronts and `folio_v` for backs. Each numbering system stands alone. Both `start` and `end` are inclusive positive integers up to 12 digits without leading zeros. Use the same value twice for a single page. Keep labels such as “12a” verbatim in your journal and use PDF or frame numbers here.
- With `access=open`, use `full;all` only after reading every row and column. For a sample, enter `partial` and describe the exact fields or lines in `fields`. For OCR without visual verification, enter `ocr` and the scope. Split a range at each gap or change of method.
- Use `blocked` for inaccessible material, `missing` for a gap in this copy and `unchecked` for positions still awaiting inspection. All three require `method=none` and `fields=none`. These ranges only mark gaps. Keep a catalog entry with no known frame numbers in the search journal.
- Enter the researcher in `reader` and the attempt date in `date` as YYYY-MM-DD. For an overlap with an earlier row for the same book, copy and unit, give the previous ID in `repeat_of` and explain the retry in `reason`. Keep the first entry in place. If the overlap covers several different attempts, split it for precise references. For new ranges leave both final fields blank.

A zero exit code means the format and consistency checks passed. In a copy of the example, try changing A2 from `missing;none;none` to `missing;full;all`. The program should stop with an error. For reading quality, use the [reading guide](READING.md).
