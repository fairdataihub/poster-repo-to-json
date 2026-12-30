#!/usr/bin/env python3
"""
Harvest posters from Zenodo and Figshare for a date window and convert them to JSON.

One resumable job per output root. Each stage skips work already on disk, so
rerunning the same command picks up where the last run stopped:

  1. list     posters published in [--since, --until] (keyset paging past the 10k cap)
  2. download the poster file and its repository metadata
  3. screen   PosterSentry drops files that are not posters (PDFs only)
  4. extract  poster2json in two phases per chunk: text for the chunk, then one
              resident structuring model (fits an 8 GB card with LightOnOCR)
  5. merge    run_merge.py --root: repository metadata + extraction -> merged JSON

Layout under --root:
  listing/<repo>.json              stubs (Figshare) or full records (Zenodo)
  state/<repo>_attempted.txt       record ids already tried in stage 2
  downloads/<repo>/<repo>_<id>_<file>
  metadata/<repo>/<id>.json
  qc/sentry.tsv                    path, is_poster, confidence
  extractions/<stem>_extracted.json (+ _raw_text/)
  converted/, merged/              written by run_merge.py

Examples:
  # posters never harvested before, through 2025
  harvest_and_extract.py --root ~/poster-runs/backlog-le2025 --since 2012-01-01 \\
      --until 2025-12-31 --exclude-ids harvested_ids.txt --text-engine lightonocr

  # everything published in 2026
  harvest_and_extract.py --root ~/poster-runs/2026 --since 2026-01-01 --until 2026-12-31
"""
import argparse
import csv
import json
import logging
import subprocess
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("harvest")

REPOS = ("figshare", "zenodo")
POSTER_EXTS = {".pdf", ".png", ".jpg", ".jpeg"}


def load_exclusions(path):
    """'figshare:123' or 'zenodo:456' per line; a bare id applies to every repository."""
    out = {r: set() for r in REPOS}
    if not path:
        return out
    for line in Path(path).read_text(encoding="utf-8").split():
        repo, _, rec_id = line.strip().rpartition(":")
        for r in ([repo] if repo else REPOS):
            out.setdefault(r, set()).add(rec_id)
    return out


def stage_list(root, repo, since, until, refresh):
    out = root / "listing" / f"{repo}.json"
    if out.exists() and not refresh:
        return json.loads(out.read_text(encoding="utf-8"))
    out.parent.mkdir(parents=True, exist_ok=True)
    if repo == "figshare":
        from poster_scraper.figshare import FigshareScraper

        items = FigshareScraper().search_posters(since=since, until=until)
    else:
        from poster_scraper.zenodo import ZenodoScraper

        items = list(ZenodoScraper().fetch_posters(since=since, until=until))
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    tmp.replace(out)
    logger.info(f"{repo}: listed {len(items)} posters {since} to {until}")
    return items


def stage_download(root, repo, items, exclude):
    from poster_scraper.downloader import PosterDownloader

    state = root / "state" / f"{repo}_attempted.txt"
    state.parent.mkdir(parents=True, exist_ok=True)
    attempted = set(state.read_text().split()) if state.exists() else set()
    dl = PosterDownloader(output_dir=str(root))
    figshare = None
    if repo == "figshare":
        from poster_scraper.figshare import FigshareScraper

        figshare = FigshareScraper()

    todo = [it for it in items
            if str(it.get("id")) not in exclude and str(it.get("id")) not in attempted]
    logger.info(f"{repo}: {len(todo)} to download ({len(attempted)} tried before, "
                f"{sum(1 for it in items if str(it.get('id')) in exclude)} excluded)")
    with state.open("a") as log:
        for n, item in enumerate(todo, 1):
            rec_id = str(item.get("id"))
            record = figshare.fetch_article_details(rec_id) if figshare else item
            if record:
                dl.download_record(record, repo)
            # A failed details call is retried on the next run; anything else
            # (downloaded, closed, no poster file) is final.
            if record:
                log.write(rec_id + "\n")
                log.flush()
            if n % 100 == 0:
                logger.info(f"{repo}: {n}/{len(todo)} downloads tried; {dl.stats}")
    logger.info(f"{repo}: downloads done; {dl.stats}")


def stage_screen(root):
    """PosterSentry over every downloaded PDF not yet screened. Returns the files to extract."""
    tsv = root / "qc" / "sentry.tsv"
    tsv.parent.mkdir(parents=True, exist_ok=True)
    seen = {}
    if tsv.exists():
        with tsv.open(encoding="utf-8") as f:
            for row in csv.reader(f, delimiter="\t"):
                if len(row) >= 2:
                    seen[row[0]] = row[1] == "1"
    files = sorted(p for p in (root / "downloads").rglob("*")
                   if p.is_file() and p.suffix.lower() in POSTER_EXTS)
    todo = [p for p in files if p.suffix.lower() == ".pdf" and str(p) not in seen]
    if todo:
        from poster_sentry import PosterSentry

        sentry = PosterSentry()
        sentry.initialize()
        with tsv.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            for p in todo:
                try:
                    r = sentry.classify(str(p))
                    ok, conf = bool(r.get("is_poster")), float(r.get("confidence", 0.0))
                except Exception as e:  # noqa: BLE001 - an unreadable file is not a poster
                    logger.warning(f"PosterSentry failed on {p.name}: {e}")
                    ok, conf = False, 0.0
                w.writerow([str(p), "1" if ok else "0", f"{conf:.3f}"])
                f.flush()
                seen[str(p)] = ok
    keep = [p for p in files if p.suffix.lower() != ".pdf" or seen.get(str(p))]
    logger.info(f"screen: {len(keep)} posters to extract, "
                f"{sum(1 for v in seen.values() if not v)} screened out")
    return keep


def _gpu_lock(path):
    """Hold an exclusive lock on `path` (a no-op when None) so jobs sharing a GPU take turns."""
    import contextlib
    import fcntl

    @contextlib.contextmanager
    def held():
        if not path:
            yield
            return
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)
    return held()


def screened(root):
    """Files PosterSentry has passed (from qc/sentry.tsv) plus downloaded images."""
    tsv = root / "qc" / "sentry.tsv"
    keep = set()
    if tsv.exists():
        with tsv.open(encoding="utf-8") as f:
            keep = {row[0] for row in csv.reader(f, delimiter="\t") if len(row) >= 2 and row[1] == "1"}
    files = [p for p in (root / "downloads").rglob("*")
             if p.is_file() and p.suffix.lower() in POSTER_EXTS
             and (p.suffix.lower() != ".pdf" or str(p) in keep)]
    return sorted(files)


def stage_extract(root, files, text_engine, chunk, gpu_lock=None):
    from poster2json.extract import extract_posters

    out = root / "extractions"
    out.mkdir(parents=True, exist_ok=True)
    ok = err = 0
    for i in range(0, len(files), chunk):
        part = files[i:i + chunk]
        # The lock is taken per chunk, so two jobs on one card alternate chunks
        # instead of one waiting for the other to finish everything.
        with _gpu_lock(gpu_lock):
            for _path, result in extract_posters(part, str(out), text_engine=text_engine):
                if "error" in result:
                    err += 1
                else:
                    ok += 1
        logger.info(f"extract: through {min(i + chunk, len(files))}/{len(files)} "
                    f"({ok} new ok, {err} errors this run)")


def stage_merge(root):
    script = Path(__file__).resolve().parent / "post_processing" / "run_merge.py"
    subprocess.run([sys.executable, str(script), "--root", str(root)], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--since", required=True, help="YYYY-MM-DD")
    ap.add_argument("--until", required=True, help="YYYY-MM-DD (inclusive)")
    ap.add_argument("--repos", default="figshare,zenodo")
    ap.add_argument("--exclude-ids", help="ids already harvested elsewhere (repo:id per line)")
    ap.add_argument("--text-engine", default="lightonocr", choices=["lightonocr", "pdfplumber"])
    ap.add_argument("--chunk", type=int, default=50,
                    help="posters per text-then-structure cycle (results land per chunk)")
    ap.add_argument("--gpu-lock", type=Path, default=None,
                    help="lock file shared by jobs on the same GPU; each chunk holds it")
    ap.add_argument("--refresh-listing", action="store_true",
                    help="list again even if listing/<repo>.json exists")
    ap.add_argument("--stages", default="list,download,screen,extract,merge")
    args = ap.parse_args()

    root = args.root.expanduser()
    root.mkdir(parents=True, exist_ok=True)
    stages = set(args.stages.split(","))
    exclude = load_exclusions(args.exclude_ids)

    for repo in args.repos.split(","):
        if stages & {"list", "download"}:
            items = stage_list(root, repo, args.since, args.until, args.refresh_listing)
            if "download" in stages:
                stage_download(root, repo, items, exclude.get(repo, set()))
    files = stage_screen(root) if "screen" in stages else []
    if "extract" in stages:
        if "screen" not in stages:
            # Screening runs elsewhere (its own process): extract only what it
            # has passed, plus images, which PosterSentry does not screen.
            files = screened(root)
        stage_extract(root, files, args.text_engine, args.chunk, args.gpu_lock)
    if "merge" in stages:
        stage_merge(root)
    logger.info("done")


if __name__ == "__main__":
    main()
