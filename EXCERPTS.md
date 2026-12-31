# Showing a document excerpt in a local album

The album uses text by default. Allow an image only when the family and the source’s terms permit that exact fragment for the intended audience. Anyone with the HTML file can extract its pixels. A human must check the crop for adjacent entries, signatures, addresses and other people’s information. The program cannot recognise private text.

## Prepare a private preview

1. Preserve the original. Export a working page into `05_Documents` or `04_Photos` as a flattened, upright, non-interlaced 8-bit RGB or grayscale PNG with no transparency. Use a trusted local editor. For a PDF or JPEG, export one page first. Input limits are 48 MiB, 20 million pixels and 20,000 pixels per side. In the private journal record the source, page, working copy and its hash. Check that the selected mention actually appears in the rectangle.
2. In the central project create the optional `06_Research/excerpts.csv` using UTF-8 and semicolons. Ask the coordinator to maintain it. This invented example assumes an existing link between C1 and M1 in evidence.csv and a page you supplied. Demo does not include that scan.

~~~csv
claim;mention;image;x;y;width;height;sha256;permission
C1;M1;05_Documents/page.png;120;240;640;90;;no
~~~

Use one row per claim. Coordinates count pixels from the top left, starting at zero. The example includes x=120 through 759 and y=240 through 329. The crop must fit the image, cover at most half the original area, and stay within 2400 × 1200 and one million pixels. Choose the smallest legible rectangle. If neighbouring text intrudes, choose a smaller area or omit the image.

3. In the trusted project folder run the command below. It checks the central tables and creates a separate, private PNG under `06_Research`. Keep that folder restricted. The original and the CSV remain untouched.

~~~sh
python excerpts.py preview C1
~~~

From another trusted copy of the same kit edition, insert `--root "PROJECT_PATH"` before `preview`. Inspect the file printed by the command at full size. Compare it to the whole page, check the claim and review the public-facing source caption. If any part is questionable, leave permission at no.

## Approve, verify or withdraw

After human approval, record the reviewer, date, scope and permission in the private journal. Paste the printed SHA-256 of the **preview PNG** into `sha256` and set `permission` to `yes`. The person, claim and any linked parent must also be approved for display. Keep paths, private identifiers and editorial notes out of visible text and captions.

~~~sh
python kit.py show
python checks.py album
~~~

Open `11_Publications/album.html` offline and expand **Source** under the event. The program regenerates the crop, compares its SHA-256, and embeds a fresh PNG containing only the selected pixels. No source path, crop coordinates, original PNG metadata or preview checksum is added by the excerpt tool. The total limit is 24 MiB of PNG data before base64 encoding. The hash identifies the resulting pixels as encoded, not the reviewer or source provenance. Review the image again if its source, context, audience or encoding changes.

To withdraw consent set permission to no, rebuild and verify. If generation fails, suspend viewing. A previous album may remain on disk. Earlier copies and private previews must be handled separately. Follow the [shared folder rules](TEAM.md).
