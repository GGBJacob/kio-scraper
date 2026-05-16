import gzip
import json
from pathlib import Path

from parsers.html_parser import *

INPUT_DIR = Path("data/html")
OUTPUT_DIR = Path("data/parsed")
OUTPUT_FILE = Path("data/results.jsonl")
KIO_PATH = Path("data/kio_orzeczenia.json")


def iter_html_files():
    yield from INPUT_DIR.rglob("*.html.gz")


def read_html(path: Path) -> str:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return f.read()


def append_result(record: dict):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def shard_dir(base: Path, judgment_id: int) -> Path:
    shard = f"{judgment_id // 1000:05d}"
    return base / shard


def output_path(judgment_id: int) -> Path:
    return shard_dir(OUTPUT_DIR, judgment_id) / f"{judgment_id}.json"


def load_kio(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return {item["id"]: item for item in data}


def join_datasets(kio_api, parsed):
    result = kio_api

    result["protokolant"] = parsed["protokolant"]
    result["text"] = {
        "tresc":parsed["tresc"],
        "uzasadnienie":parsed["uzasadnienie"]
    }
    return result

def process_file(path: Path, kio_map: dict):
    html = read_html(path)

    parsed = parse_document(html)

    judgment_id = int(path.name.split(".")[0])

    report = build_report(judgment_id, parsed)

    parsed = join_datasets(kio_map.get(judgment_id), parsed)
    out_path = output_path(judgment_id)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(parsed, f, ensure_ascii=False, indent=2)


    record = {
        "id": judgment_id,
        "report": {
            "ok": report.ok,
            "warnings": report.warnings,
            "has_tresc": report.has_tresc,
            "has_uzasadnienie": report.has_uzasadnienie,
            "has_judges": report.has_judges,
            "has_protokolant": report.has_protokolant,
        }
    }

    append_result(record)

    print(f"OK {path}")


if __name__ == "__main__":

    kio_map = load_kio(KIO_PATH)

    for path in iter_html_files():
        try:
            process_file(path, kio_map)

        except Exception as e:
            print(f"ERROR {path}: {e}")
