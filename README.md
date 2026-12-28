# FlitPDF size check

Find PDFs that exceed a portal's per-file upload limit before submitting a folder of documents. This Python 3.9+ command-line tool runs offline, uses only the standard library and leaves the originals unchanged.

## Examples

Run from the directory containing `pdf_size.py`.

```sh
python pdf_size.py 200KB application.pdf
python pdf_size.py 2MiB -r documents > report.csv
python -m unittest
```

The CSV lists each file's size, excess bytes and required percentage reduction. A 250,000-byte PDF exceeds a 200 KB limit by 50,000 bytes and needs a 20% reduction. Exactly 200,000 bytes passes.

Use KB and MB for decimal limits or KiB and MiB for binary limits. Folder scans include PDF extensions regardless of case. Add `-r` to include subfolders. The header check catches obvious file type mistakes, but does not validate the full PDF.

Exit codes are 0 when all files fit, 1 when any file exceeds the limit and 2 for input errors or no files.

## After checking

For a file over the limit, [FlitPDF’s browser compressor](https://flitpdf.com/compress-pdf) can try reducing the PDF structure without resampling images. Scan-heavy files may require re-exporting at a lower resolution. Run the check again on the result.
