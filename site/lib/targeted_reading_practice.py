"""Original supplementary exercises for selected public pages.

These examples are written separately from the book explanations.
"""
from lib.render import esc

CASES = {
    34: [
        "than appears",
        "比較の後半に省略されている内容を補ってみましょう。",
        "There is more information in the appendix than appears in the summary.",
        "than 以下は「要約に現れる情報」よりも付録の情報が多いという比較です。more が information の量を比べていることを先に押さえます。"
    ],
    81: [
        "But for",
        "仮定している事実と結果を分けて読んでください。",
        "But for the backup, we would have lost the records.",
        "実際にはバックアップがありました。But for the backup は「バックアップがなかったなら」、would have lost はその場合の過去の結果です。"
    ],
    84: [
        "I wish",
        "願いが向いている時点を確認してください。",
        "I wish I had saved the earlier version.",
        "had saved は過去の事実に反する願いです。今の願いでも、保存しなかった時点は過去にあります。"
    ],
    117: [
        "Comparison with",
        "主語が人ではない文を、行為の順に言い換えましょう。",
        "A second reading revealed the missing date.",
        "文法上の主語は A second reading です。「もう一度読むと日付が抜けていると分かった」とすると、読み直しが発見につながった関係が明確になります。"
    ],
    138: [
        "It is one thing",
        "二つの行為の難しさがどう対比されているか考えましょう。",
        "It is one thing to list the risks, and quite another to measure them.",
        "危険を列挙することと測定することを区別しています。quite another が、後者には別の難しさがあることを強めています。"
    ],
    154: [
        "it is the effect",
        "二つの it を文の形から見分けてください。",
        "The wording changed, but it was the timing that mattered.",
        "it was X that ... は X を強調する形です。この例では the timing に焦点があり、it 自体が wording を指すわけではありません。"
    ],
    162: [
        "replete with",
        "前後の対比から二つの語の意味を推測してください。",
        "The appendix is full of figures but short on explanations.",
        "full of と short on が対になり、数字は多い一方で説明は不足していると読めます。replete with と devoid of も量の対比を示しますが、devoid of は欠如を強く表します。"
    ],
    193: [
        "describes itself",
        "自己評価と周囲の認識を分けて読みましょう。",
        "The shop calls itself a local landmark, yet few residents know its name.",
        "calls itself は店自身の主張です。yet 以下で住民の認識とのずれが示され、最初の評価をそのまま事実として受け取れないことが分かります。"
    ],
}


def render(problem):
    case = CASES.get(problem["id"])
    if not case:
        return ""
    anchor, prompt, example, answer = case
    if anchor not in problem["sentence_en"]:
        raise ValueError(f"Practice for {problem['id']} needs review: source sentence changed")
    return (
        '<section class="note-box" lang="ja"><h2>別の英文で確かめる</h2>'
        f'<p>{esc(prompt)}</p><p>{esc(example)}</p>'
        f'<details><summary>解説を確認</summary>'
        f'<p>{esc(answer)}</p></details></section>'
    )
