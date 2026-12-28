"""Original sentence-structure exercises for the public reading guide."""
from lib.render import esc

# Sentence, question, choices, answer index, explanation
CASES = [
    (
        "The files that the assistant copied were incomplete.",
        "文全体の主節の動詞はどれですか。",
        ["copied", "were", "incomplete"], 1,
        "主節は The files were incomplete です。that the assistant copied は files を限定します。copied はその関係詞節の動詞で、incomplete は were の補語です。",
    ),
    (
        "The claim that the figures were final surprised the auditors.",
        "that 以下は何を表していますか。",
        ["claim の内容", "claim を主語にする関係詞節", "auditors を修飾する節"], 0,
        "「数字は確定しているという主張」の内容を that 節が示します。the figures が主語、were が動詞を持つ完全な節です。主節は The claim surprised the auditors です。",
    ),
    (
        "Only after the test ended did the team publish the results.",
        "主節の動詞を助動詞も含めて選んでください。",
        ["the test ended", "did publish", "the results"], 1,
        "Only after ... が文頭に出ると、主節では did the team publish の語順になります。ended は after 節の動詞です。通常の語順なら the team published the results です。",
    ),
    (
        "The notes that the analyst revised were missing.",
        "最初の例と同じ方法で、主節の動詞を選んでください。",
        ["revised", "missing", "were"], 2,
        "主節は The notes were missing です。that the analyst revised を外すと骨格が残ります。revised の目的語は that が受ける notes です。",
    ),
]


def render():
    items = []
    for n, (sentence, question, choices, answer, reason) in enumerate(CASES, 1):
        buttons = "".join(
            f'<li><button type="button" class="choice" data-index="{i}">'
            f'<span class="marker">{chr(65+i)}</span><span class="label">{esc(c)}</span></button></li>'
            for i, c in enumerate(choices))
        items.append(
            f'<div class="quiz" data-quiz data-answer="{answer}"><h3>問題 {n}</h3>'
            f'<p class="sentence-en" lang="en">{esc(sentence)}</p><p class="question-ja">{esc(question)}</p>'
            f'<ul class="choices">{buttons}</ul><p class="verdict" role="status"></p>'
            f'<div class="answer-panel"><p>正解　{esc(choices[answer])}</p><p>{esc(reason)}</p></div>'
            f'<noscript><details><summary>解答と理由</summary><p>{esc(choices[answer])}　{esc(reason)}</p></details></noscript></div>')
    return ('<section aria-labelledby="structure-practice"><h2 id="structure-practice">英文の構造を見分ける練習</h2>'
            '<p>関係詞節・内容を示す that 節・倒置を見分けます。最後の問題では、最初の文と同じ手順を別の英文に使ってください。</p>'
            + "".join(items) + '</section>')
