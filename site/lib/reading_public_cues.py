"""Short, independently written prompts for selected public reading exercises.

These prompts direct attention to the sentence. They do not contain the
book-only explanations stored in explanation_ja.
"""

CUES = {
    1: ("That the committee approved the proposal without a single objection", "That で始まる部分を括弧で囲み、その直後の動詞が誰の反応につながるか考えてください。"),
    4: ("Attempts to explain the phenomenon", "Attempts を含む部分をひとまとまりにして、後ろの have とつながる主語を探してください。"),
    7: ("Some problems demand immediate action; others, patient observation.", "セミコロンの左右で、問題の種類と求められる対応を並べてみましょう。右側で省かれた語を補えますか。"),
    13: ("Not until the final chapter", "冒頭の時点を括り、does の後ろを「誰が・何をする」の順で読み直してください。"),
    19: ("not so much in what it says as in what it makes you think", "左右の what 節を別々に短く言い換えてから、本の価値がどちらに置かれているか比べましょう。"),
    21: ("who everyone believed would win", "everyone believed をいったん脇に置き、who と would win のつながりを確かめてください。"),
    24: ("To hear him speak", "冒頭を「もし話すのを聞いたら」と仮に置き、後半の you would think とつなげてみましょう。"),
    25: ("didn't marry him because he was rich", "not と because がそれぞれどこまでに掛かるか区切り、読みを変える文脈を考えてください。"),
    27: ("Young as he was", "Young の位置を変えた言い方を考え、後半との対比から as の働きを選んでください。"),
    29: ("The negotiations having collapsed", "having collapsed の主語を確認し、コンマ後の both sides との時間関係を考えてください。"),
    30: ("his eyes fixed on a sentence", "his eyes の状態を、主節の he sat と分けて読み取ってください。"),
    89: ("only to see it rejected", "years と five-minute meeting の時間差に注目し、前半の努力と後半の出来事をつないでみましょう。"),
    119: ("One thing kept the project alive:", "コロン前の one thing が指すものを、後ろの節から取り出してみましょう。"),
    127: ("which once belonged to science fiction", "which の直前だけで判断せず、文頭の主語から now belongs までをつないでください。"),
    139: ("honor a check drawn on a closed account", "銀行の動作と check の状態を分け、honor がこの場面で何を指すか考えてください。"),
    151: ("did so with even less hesitation", "did so を前半の動作に置き換え、with 以下が加える情報を確認してください。"),
    159: ("so flimsy that even the prosecutor", "so ... that の後半で検察官がどう感じたかを手がかりに、flimsy の意味を絞ってください。"),
    167: ("nothing if not thorough", "nothing と not を逐語訳した読みと、thorough の程度を表す読みを比べてください。"),
    175: ("Admittedly, the sample was small.", "however の前後で、認めている点とそれでも述べたい点を一つずつ取り出してください。"),
    183: ("The witness examined by the defense", "examined と contradicted をそれぞれ主節の動詞と仮定し、残りの語順が成立するか試してください。"),
    191: ("you got what you paid for", "cheap と後半の決まり文句をつなぎ、料金と宿の評価がどう対応するか考えてください。"),
    196: ("What he lacked in experience", "文頭の What 節を made up for の後ろに戻し、何を何で補ったのか整理してみましょう。"),
}


def get_cue(problem):
    cue = CUES.get(problem["id"])
    if cue and cue[0] not in problem["sentence_en"]:
        raise ValueError(f"Reading cue no longer matches sentence {problem['id']}")
    return cue


def render(problem):
    from lib.render import esc

    cue = get_cue(problem)
    if not cue:
        return ""
    focus, prompt = cue
    return (f'<details class="note-box"><summary>考える手がかり</summary>'
            f'<p><q lang="en">{esc(focus)}</q></p><p>{esc(prompt)}</p></details>')
