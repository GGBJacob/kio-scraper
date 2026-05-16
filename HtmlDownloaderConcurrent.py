import gzip
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

thread_local = threading.local()
print_lock = threading.Lock()


def get_session():
    if not hasattr(thread_local, "session"):
        session = requests.Session()

        session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            )
        })

        thread_local.session = session

    return thread_local.session


def print_log(itr, case_id, msg):
    with print_lock:
        print(f"[i={itr}][{case_id}] {msg}", flush=True)


class HtmlDownloader:
    def __init__(self, workers=8):
        self.BASE_URL = "https://www.saos.org.pl"

        self.targets_path = Path("data/crawl_targets.jsonl")
        self.output_dir = Path("data/html")

        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.workers = workers

    def html_path(self, judgment_id: int) -> Path:
        shard = f"{judgment_id // 1000:05d}"

        shard_dir = self.output_dir / shard
        shard_dir.mkdir(exist_ok=True)

        return shard_dir / f"{judgment_id}.html.gz"

    def save_html(self, judgment_id: int, html: str):

        path = self.html_path(judgment_id)

        tmp_path = path.with_suffix(".tmp")

        with gzip.open(tmp_path, "wt", encoding="utf-8") as gz:
            gz.write(html)

        tmp_path.rename(path)

    def get_url(self, judgment_id: int) -> str:
        return f"{self.BASE_URL}/judgments/{judgment_id}"

    def already_downloaded(self, judgment_id: int) -> bool:
        return os.path.exists(self.html_path(judgment_id))

    def download_document(self, row):

        judgment_id = row["id"]

        if self.already_downloaded(judgment_id):
            return judgment_id, "skipped", 0

        url = self.get_url(judgment_id)

        session = get_session()

        start = time.time()

        r = session.get(
            url,
            timeout=(10, 60)
        )

        r.raise_for_status()

        self.save_html(judgment_id, r.text)

        elapsed = time.time() - start

        return judgment_id, "downloaded", elapsed

    def process_row(self, i, row):

        judgment_id = row["id"]

        try:
            judgment_id, status, elapsed = self.download_document(row)

            if status == "downloaded":
                print_log(i, judgment_id, f"OK {elapsed:.2f}s")

            else:
                print_log(i, judgment_id, "SKIP")

        except Exception as e:
            print_log(i, judgment_id, f"ERROR:{e}")

    def start_downloading(self):

        rows = []

        with open(self.targets_path, "r", encoding="utf-8") as f:
            for i, line in enumerate(f, start=1):
                rows.append((i, json.loads(line)))

        with ThreadPoolExecutor(max_workers=self.workers) as executor:

            futures = [
                executor.submit(self.process_row, i, row)
                for i, row in rows
            ]

            for future in as_completed(futures):
                future.result()


if __name__ == "__main__":
    HtmlDownloader(workers=4).start_downloading()
