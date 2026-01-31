import shutil
import sys
import traceback
from pathlib import Path
from urllib.parse import unquote

SCRIPT_DIR = Path(__file__).resolve().parent

# 対象ディレクトリ（必要に応じて変更）
BASE_DIR = (SCRIPT_DIR / ".." / "fswiki-data copy").resolve()
OUTPUT_DIR = (SCRIPT_DIR / ".." / "markdown").resolve()


def url_decode_filename(name: str) -> str:
    """URLデコード。UTF-8失敗時はCP932/EUC-JPを試行"""
    for encoding in ("utf-8", "cp932", "euc_jp"):
        try:
            decoded = unquote(name, encoding=encoding, errors="strict")
            # 文字化け検出： replacement char または単独のLatin拡張文字のみ
            if "\ufffd" in decoded:
                continue
            return decoded
        except UnicodeDecodeError:
            continue
    return unquote(name, encoding="utf-8", errors="replace")


def main():
    if not BASE_DIR.exists():
        sys.exit(f"エラー: 入力ディレクトリが見つかりません: {BASE_DIR}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    wiki_files = [p for p in sorted(BASE_DIR.glob("*.wiki")) if not p.name.startswith("._")]

    log_path = SCRIPT_DIR / "rename_log.txt"

    def log(msg: str):
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
        print(msg, flush=True)

    if log_path.exists():
        log_path.unlink()

    log(f"入力: {BASE_DIR} ({len(wiki_files)} ファイル)")
    log(f"出力: {OUTPUT_DIR}\n")

    converted = 0
    for path in wiki_files:
        original_name = path.name

        decoded = url_decode_filename(original_name)
        decoded = decoded.replace("/", "-")

        new_name = Path(decoded).with_suffix(".md").name
        new_path = OUTPUT_DIR / new_name

        if new_path.exists():
            log(f"SKIP (exists): {new_name}")
            continue

        shutil.copy2(path, new_path)
        log(f"{original_name} -> {OUTPUT_DIR.name}/{new_name}")
        converted += 1

    log(f"\n完了: {converted} ファイルを変換しました")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        err_path = SCRIPT_DIR / "rename_error.txt"
        with open(err_path, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        raise

