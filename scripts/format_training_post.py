# -*- coding: utf-8 -*-
"""一般英単語(旧 english-learner「こつこつ英単語」)の投稿整形。

data/training/{cat}.jsonl(id,word,meaning,example,example_ja,tag)を読み、
WORDS_PER_POST 語ずつ「単語 = 意味」で1投稿に整形する。
english-learner と同じ 6語/投稿 にして進捗(cursor=語インデックス)を引き継ぐ。

使い方:
    python scripts/format_training_post.py news            # 先頭6語を表示
    python scripts/format_training_post.py drama --cursor 12
"""
import argparse
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "training"
WORDS_PER_POST = 6
THREADS_LIMIT = 500

# cat -> サイトの slug / 見出し / ハッシュタグ(Threadsは1投稿=タグ1個のみ有効)
TRAINING = {
    "news": {"slug": "news", "file": "news.jsonl", "title": "ニュース英単語", "hashtag": "#ニュース英語"},
    "drama": {"slug": "drama", "file": "drama.jsonl", "title": "ドラマ英単語", "hashtag": "#英語ドラマ"},
    "phrasal": {"slug": "phrasal", "file": "phrasal.jsonl", "title": "句動詞", "hashtag": "#句動詞"},
    "idioms": {"slug": "idioms", "file": "idioms.jsonl", "title": "イディオム", "hashtag": "#イディオム"},
    "eiken_pre1": {"slug": "eiken-pre1", "file": "eiken_pre1.jsonl", "title": "英検準1級 英単語", "hashtag": "#英検準1級"},
}

# 既存の均等配分から、反応が良いイディオムの比率を増やす比較運用。
LEGACY_ROTATION = ["news", "drama", "phrasal", "idioms", "eiken_pre1"]
ROTATION = ["idioms", "news", "phrasal", "idioms", "drama",
            "idioms", "eiken_pre1", "phrasal", "idioms", "drama"]
IDIOM_VARIANTS = ("control", "hook", "quiz")


def resolve_rotation(acc):
    """旧既定値のみ移行し、独自設定とカテゴリ別カーソルは維持する。"""
    old = acc.get("rotation") or LEGACY_ROTATION
    index = int(acc.get("rot_index", 0)) % len(old)
    if old == LEGACY_ROTATION:
        return list(ROTATION), ROTATION.index(old[index])
    return list(old), index


def choose_variant(acc, cat):
    if cat != "idioms":
        return "control"
    counts = acc.setdefault("training_format_counts", {})
    n = int(counts.get(cat, 0))
    counts[cat] = n + 1
    return IDIOM_VARIANTS[n % len(IDIOM_VARIANTS)]


def load_words(cat):
    path = DATA_DIR / TRAINING[cat]["file"]
    words = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                words.append(json.loads(line))
    return words


def pick_chunk(words, cursor, size=WORDS_PER_POST):
    """cursor(語インデックス)から size 語を、末尾を回り込みながら取り出す。"""
    n = len(words)
    return [words[(cursor + i) % n] for i in range(size)]


def build_post(cat, rows, variant="control"):
    cfg = TRAINING[cat]
    first, last = rows[0]["id"], rows[-1]["id"]
    head = f"【{cfg['title']} No.{first}-{last}】"
    lines = [head, ""]
    lines += [f"・{r['word']} = {r['meaning']}" for r in rows]
    lines += ["", cfg["hashtag"]]
    control = "\n".join(lines)
    if cat != "idioms" or variant == "control":
        return control
    if variant == "hook":
        lines[0] = f"意味まで言える？ 英語のイディオム{len(rows)}選（No.{first}-{last}）"
        lines.insert(-1, "毎日、英語表現を少しずつ。")
    elif variant == "quiz":
        # 最初の1語を例文付きの問いにし、残り5語は従来どおり。
        # 原稿は一般英語データだけ。答えは既存の遅延リプライへ。
        q = rows[0]
        if not q.get("example"):
            return control
        lines = [f"この英語表現、どういう意味？（No.{first}-{last}）", "",
                 q["example"], f"Q. {q['word']} の意味は？", "",
                 "今日の残りのイディオム："]
        lines += [f"・{r['word']} = {r['meaning']}" for r in rows[1:]]
        lines += ["", "答えは次回の復習リプライで。", cfg["hashtag"]]
    else:
        raise ValueError(f"unknown training variant: {variant}")
    text = "\n".join(lines)
    return text if len(text) <= THREADS_LIMIT else control


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cat", choices=list(TRAINING))
    ap.add_argument("--cursor", type=int, default=0, help="語インデックス(0始まり)")
    args = ap.parse_args()
    words = load_words(args.cat)
    rows = pick_chunk(words, args.cursor % len(words))
    post = build_post(args.cat, rows)
    n = len(post)
    warn = "  ⚠ 500超" if n > THREADS_LIMIT else ""
    print(f"----- {args.cat} cursor={args.cursor} ({n}/{THREADS_LIMIT}){warn} -----")
    print(post)


if __name__ == "__main__":
    main()
