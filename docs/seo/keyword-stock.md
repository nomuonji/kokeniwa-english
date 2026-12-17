# SEO keyword research stock — Kokeniwa english

Updated: 2026-12-14. Canonical research stock for this repository. Not a publication or deployment instruction.

## Article ownership and duplication gate (2026-12-14)

Every keyword row has a coverage status and a single existing page when applicable. URLs are verified against the repository's generated `dist` routes; this is not a claim of production deployment or Google indexation.

- **covered**: an existing page addresses the core search intent. Do not create a competing page; improve the linked page if needed.
- **review**: an existing page is related, but coverage of the precise intent is not established. Read its source and compare search intent before deciding whether to extend it or create a distinct page. Do not treat this as an approved new article.
- **unassigned**: no suitable existing page is assigned yet. Search the complete article inventory and source, including synonyms and other clusters, before reserving a new URL. Absence of a link does not establish a content gap.
- Before writing, check this stock across **all** groups (including baseline and edge variants), normalize synonyms, and inspect `content/blog/`, other indexable pages, and the generated sitemap. Choose one canonical URL per search intent; a new page requires a distinct intent and a short justification. Never create one article per keyword variant.
- When creating or substantially retargeting a page, update the affected rows **in the same commit/PR** to covered and the canonical URL after verifying the actual content. Do not mark merely planned or drafted pages covered. If a group spans multiple intents, update individual rows, not the entire group indiscriminately. Keep research metrics intact. Existing unrelated articles may remain outside the stock, but must still be checked for overlap.
- Preserve intentional noindex and Kindle-exclusive content. For renamed/deleted pages, update every linked row and redirects in the same change. Review actual page content rather than relying only on the URL or title.


## Evidence and selection rules

- Market: Japan / Japanese searches
- Demand: Google Ads historical average monthly searches, Dec 2025–Nov 2026; close variants may overlap. Competition index 0–100 measures paid-advertiser competition, not organic ranking difficulty.
- Organic competition below is qualitative, cluster-level unless explicitly marked. Public search observations are not a complete localized Google SERP, and no content gap is assumed merely from absence in excerpts. Unchecked queries remain unchecked.
- Do not expose Kindle-exclusive examples, bonus pages, or intentional noindex flashcards. Map synonyms to one existing or proposed page; no thin-page mass production. Verify actual page content and query intent before selecting work.
- Priority A is a research/test priority, not a rank forecast. B is secondary. Keep existing broad terms as baseline, not as default production queue.
- Read-only demand/competitor research used Keywords Operator; this repository is the requested durable source. No new keyword DB writes this round.

## Edge keyword hypotheses

Exact demand check at 2026-12-14; all listed edge terms have nonzero reported volume. Competitor observations from public search on the same date and/or autocomplete. Angles are proposed, not proven gaps.

### 挫折・反論を入口にする

**A: 競合調査優先** — 英文解釈が不要な人と必要な人を、語彙はすべて既知なのに意味が反転する同一英文で見分ける診断。『いらない』を否定から入らず検証する。読んだ直後に内容を言えない場合は構文誤読と記憶・集中の問題を分離する。短文→類題→書籍。

- Target: /blog/eibun-kaishaku-how-to/ + /reading/
- Organic competition: 未確定。Google autocompleteで『英文解釈 いらない』『英語 長文 頭に入ってこない』を確認。競合本文未照合。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文解釈 いらない | 480 | 0 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英語 長文 頭に入ってこない | 210 | 1 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英語 単語 わかるのに 読めない | 20 | 0 | covered | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英語 長文 返り読み | 10 | 1 | covered | [/blog/english-long-reading-method/](https://en.kokeniwa.net/blog/english-long-reading-method/) |
| 英語 主語 動詞 見つけ方 | 10 | 0 | covered | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |

### 契約書の論理スイッチ

**A: 既存資産で小規模検証** — 1つの架空契約文の接続語を差し替えると、何が原則・例外・条件になり誰に義務が生じるかを図示・選択演習。大文字の定義語は一般語との違いを視覚化。意味検索は一般英語も先に答え、契約用途を明示。法的助言ではなく語学教材。

- Target: /blog/legal-english-contract-terms/ (親) → 比較記事候補
- Organic competition: 高。弁護士・法務英語の専門ページが条件・優先関係・定義語まで扱う。解説だけでは勝てない。各語の正確なGoogle順位は未確認。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.
- Competitor references: https://www.gojo-partners.com/column-ps/6766/ ; https://www.mkikuchi-law.com/article/14615909.html?sp=false ; https://www.mkikuchi-law.com/article/14615907.html ; https://legal.ipec.or.jp/learning-guide2/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| subject to 意味 | 1900 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| provided that 意味 | 1300 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| notwithstanding 意味 | 880 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| to the extent 意味 | 320 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| unless otherwise 意味 | 210 | 1 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| without prejudice 意味 | 140 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| for the avoidance of doubt 意味 | 30 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| 英文契約書 大文字 なぜ | 10 | 2 | covered | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| shall will 違い 契約書 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |

### 資格不安の自己診断

**A: 商流に近い** — 受験可能性を断言する記事でなく、自作の会計知識と英文読解を分けるミニ診断。選択肢の条件・会計期間・仕訳用語のどこで詰まるかを明らかにし、必要なら既存単語帳へ。ゼロからの受験計画は別用途。

- Target: /blog/accounting-english-basics/
- Organic competition: 未確定。Autocompleteで英語苦手・できない・英語力ゼロ・レベルを観測。前回のUSCPA語彙競合は専業サービス。個別SERP要確認。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| uscpa 英語できない | 90 | 34 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| uscpa 英語力 ゼロ | 30 | 32 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| uscpa 英語レベル | 30 | 26 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| uscpa 英語 苦手 | 10 | 29 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| debit credit 覚え方 | 20 | 2 | covered | [/blog/accounting-journal-entries-english/](https://en.kokeniwa.net/blog/accounting-journal-entries-english/) |
| accrual 意味 会計 | 20 | 0 | covered | [/blog/accounting-journal-entries-english/](https://en.kokeniwa.net/blog/accounting-journal-entries-english/) |

### 辞書が教えない含意

**B: SNS横展開も検証** — 褒め言葉と嫌味の境界、同じ発話が文脈で反転する会話の二択。イディオムは意外な字義と用法を対照し、由来は裏付け可能なものだけ。空耳は権利確認済みの独自例に限定し、教材と無関係な笑いだけの流入は別扱い。

- Target: /blog/phrasal-verbs-and-idioms/ + /reading/category/tone-irony/
- Organic competition: 中〜高の仮説。映画フレーズ競合に返し方・類似表現・落とし穴まであり、一般的なニュアンス説明だけでは不十分。空耳は個別未確認。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.
- Competitor references: https://www.haradaeigo.com/movie/phrases/level/4/2/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英語 イディオム 面白い | 110 | 0 | review | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |
| 英語 皮肉 表現 | 30 | 0 | review | [/reading/category/tone-irony/](https://en.kokeniwa.net/reading/category/tone-irony/) |
| 英語 イディオム 由来 | 10 | 0 | review | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |
| 英語 空耳 面白い | 50 | 0 | unassigned | — |

## Baseline keyword stock (prior research, 2026-12-14)

The baseline is transferred from the previous Treasury batch; legacy competition/angles are retained with explicit cluster-level caveats. The edge section takes precedence in planning.

### reading

- Priority: P1
- Target: /reading/
- Organic competition: 高（競合実物あり）、個別語のGoogle順位は未確定
- Angle: 既存読解を誤訳の選択肢とその根拠に集中させ、読解ミス別の短い診断→弱点別練習→書籍という導線を検証。長文語は既存短文との意図違いで優先を落とす。
- Evidence (prior research): 英文解釈 サイトのGoogleサンプル5件に読解練習サイト、学習法動画、Q&A、読解サービスが混在。英文解釈 問題のSERPは取得失敗。競合本文は十分読めず、空白未確定。 追加の公開検索で英文構文100項目・類題・無料プリント、633枚の教材一覧、600問の構文演習を発見。単なる構文分類・類題・問題数は差別化にならない。
- Next check: 上位の無料演習実物と問題数・構造解説・ナビを比較し、長文の実在量を確認。
- Competitor references (prior research, recheck before production): https://www.ncc-g.com/site/reading-plaza/elementary/e0030_1.html ; https://www.youtube.com/watch?v=sgqxwTL8ISc ; https://sukyojuku.com/eibun-seidoku/ ; https://www.haradaeigo.com/eigopdf-download/worksheets/ ; https://e-hunter.jp/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文解釈 問題 | 210 | 1 | covered | [/reading/](https://en.kokeniwa.net/reading/) |
| 英文解釈 サイト | 170 | 1 | covered | [/reading/](https://en.kokeniwa.net/reading/) |
| 英語 長文 問題 無料 | 140 | 5 | review | [/reading/](https://en.kokeniwa.net/reading/) |
| 英文読解 問題 | 50 | 1 | covered | [/reading/](https://en.kokeniwa.net/reading/) |
| 英文解釈 問題 無料 | 20 | 1 | covered | [/reading/](https://en.kokeniwa.net/reading/) |
| 英文解釈 練習問題 | 20 | 6 | covered | [/reading/](https://en.kokeniwa.net/reading/) |
| 英語 構文 問題 | 20 | 0 | review | [/reading/](https://en.kokeniwa.net/reading/) |

### syntax

- Priority: P2狭い意図を再調査
- Target: /reading/category/
- Organic competition: 高／関係代名詞は初中級意図の不一致リスク
- Angle: 中学穴埋めと大学受験・難文誤読は異なる意図。現状は広い関係代名詞語を優先せず、先行詞候補が複数ある難文や独立分詞構文の意味上の主語など難文解釈に限定し、検索量の追加確認をする。
- Evidence (prior research): 既存サイトマップに relatives, participial-constructions, subjunctive の各カテゴリがある。個別SERP未取得。 関係代名詞の競合には中3定期テスト・高校入試用ドリルとTOEIC 66問。分詞構文には難度別30問、独立・懸垂分詞までの演習。
- Next check: 各クエリ上位の難度・出題形式と既存問題の適合を照合。
- Competitor references (prior research, recheck before production): https://goroute-plus.jp/u/EN3-U04.html ; https://scordia.net/practice/grammar/relative-pronoun ; https://promgee.com/ja/blog/participle-construction-japanese-guide

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 関係代名詞 問題 | 880 | 0 | review | [/reading/category/relatives/](https://en.kokeniwa.net/reading/category/relatives/) |
| 分詞構文 問題 | 210 | 0 | review | [/reading/category/participial-constructions/](https://en.kokeniwa.net/reading/category/participial-constructions/) |
| 英語 仮定法 問題 | 70 | 0 | review | [/reading/category/subjunctive/](https://en.kokeniwa.net/reading/category/subjunctive/) |

### legal

- Priority: P1狭い意図/P3用語集
- Target: /blog/legal-english-contract-terms/
- Organic competition: 高（専門家）
- Angle: 法的助言・単純辞書で競わず、架空契約文の主体・条件・例外・参照先を読解する教育コンテンツ。shall/may、subject to/notwithstanding、hereinafterなどを比較し、必要なら正規一次情報で照合。無料演習から法律英単語書籍へ。
- Evidence (prior research): Brave上位に弁護士の737語解説インデックス、例文集、法律事務所の用語集。本文でテーマ別ナビと義務・権限・条件等の分類を確認。Google proxy timeout。
- Next check: 個別語SERPで翻訳辞書意図と学習意図を区別。法的判断は扱わない。
- Competitor references (prior research, recheck before production): https://www.mkikuchi-law.com/category/1850518.html ; https://keiyaku-office.biz/key_expression.html ; https://www.ishioroshi.com/biz/kaisetu/keiyaku/eibun_keiyaku/index_e/keywords/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文契約書 用語集 | 720 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| hereinafter 意味 | 140 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| 英文契約書 読み方 | 40 | 57 | covered | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| shall 契約書 | 30 | 0 | covered | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| subject to 契約書 | 20 | 0 | covered | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| notwithstanding 契約書 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| 契約書 英語 用語 | 10 | 0 | covered | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| 法律英語 単語 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |

### uscpa

- Priority: P1商流検証
- Target: /blog/accounting-english-basics/
- Organic competition: 高（専業）
- Angle: 科目別の似た概念・設問の条件や時点の読み違いに絞る。自作の短い英文による診断→1000語書籍のサンプル。会計一般検索とUSCPA受験意図を別ページにする。
- Evidence (prior research): KAIROはFAR320語・AUD485語等とクイズ、合格ラボは180語と例文、別サイトは科目別学習法を提供。無料語数では勝ちにくい。
- Next check: FAR/AUD/REG別の実需要・現在の書籍掲載内容、競合の設問診断を確認。
- Competitor references (prior research, recheck before production): https://kairo-ai.jp/uscpa/vocab ; https://camp-uscpa.jp/tools/uscpa-vocabulary ; https://uscpa.prism-ai.jp/uscpa-vocabulary/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 勘定科目 英語 一覧 | 110 | 2 | covered | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| USCPA 英語 | 70 | 12 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| USCPA 単語帳 | 70 | 31 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| USCPA 英単語 | 70 | 14 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| 会計 英語 単語 | 10 | 29 | covered | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| USCPA 英語 勉強法 | 10 | 38 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |

### idiom

- Priority: P2
- Target: /blog/phrasal-verbs-and-idioms/
- Organic competition: 中〜高
- Angle: 既存の句動詞・イディオムを意味が似る表現の選択、字面通りの誤訳、場面別の使い分けで編集。意味一覧と誤用診断をつなぎ、SNSで反応した表現を候補にする。全文カードや有料例文はnoindex維持。
- Evidence (prior research): 10問クイズ・間違い復習、40表現の動画と訳・例文がある。クイズの有無だけでは優位にならない。
- Next check: テーマ別の細分検索を調べ、既存記事と競合の例文・誤答説明を比較。
- Competitor references (prior research, recheck before production): https://okuzeka.com/ja/tools/idioms ; https://www.haradaeigo.com/eigotaizen/hack/idioms/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英語 イディオム | 1900 | 5 | review | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |
| 英語 イディオム 一覧 | 880 | 4 | review | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |
| 英語 句動詞 | 720 | 12 | covered | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |
| 英語 句動詞 一覧 | 320 | 6 | review | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |
| 英語 熟語 クイズ | 30 | 0 | review | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |
| 英語 句動詞 覚え方 | 10 | 10 | covered | [/blog/english-phrasal-verbs-study/](https://en.kokeniwa.net/blog/english-phrasal-verbs-study/) |
| 英語 イディオム クイズ | 10 | 0 | review | [/blog/phrasal-verbs-and-idioms/](https://en.kokeniwa.net/blog/phrasal-verbs-and-idioms/) |

### eiken

- Priority: P2
- Target: /blog/eiken-pre1-vocabulary/
- Organic competition: 高
- Angle: 公開ブログを入口に、既存1500語から限定の診断テスト（誤答分類・再挑戦・似た語の識別）を設ける仮説。全語一覧・例文・特典の公開はしない。一覧検索には限定公開を明記し、意図不一致なら狙わない。
- Evidence (prior research): 無料4択、音声、誤答保存、290セットを提供する競合あり。Googleサンプルに1925語無料クイズもある。単に無料テストでは差別化不足。
- Next check: 既存カードとの重複と商品制約を確認し、誤答分類が競合より有用か試す。
- Competitor references (prior research, recheck before production): https://quiz-park.jp/tango/eikenpre1/ ; https://drillbox.jp/grade-p1/ ; https://ccn.jp/english/online/eiken-kyozai/eiken-pre1/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英検準1級 単語 テスト | 880 | 4 | review | [/blog/eiken-pre1-vocabulary/](https://en.kokeniwa.net/blog/eiken-pre1-vocabulary/) |
| 英検準1級 単語 一覧 | 390 | 3 | review | [/blog/eiken-pre1-vocabulary/](https://en.kokeniwa.net/blog/eiken-pre1-vocabulary/) |
| 英検準1級 単語 クイズ | 210 | 1 | review | [/blog/eiken-pre1-vocabulary/](https://en.kokeniwa.net/blog/eiken-pre1-vocabulary/) |
| 英検準1級 単語 覚え方 | 90 | 11 | covered | [/blog/eiken-pre1-vocabulary-study/](https://en.kokeniwa.net/blog/eiken-pre1-vocabulary-study/) |
| 英検準1級 単語 無料 | 40 | 4 | review | [/blog/eiken-pre1-vocabulary/](https://en.kokeniwa.net/blog/eiken-pre1-vocabulary/) |

### reading-method

- Priority: P2
- Target: /blog/eibun-kaishaku-how-to/
- Organic competition: 未確定
- Angle: 勉強法の一般論でなく、誤読例の自己診断から対応する演習へ。問題集検索は書籍比較意図と区別し、既存書籍のサンプル・対象・難度を明示。
- Evidence (prior research): 関連検索の学習法動画に全体把握から音読の方法あり。 exact SERP未確認。
- Next check: 書籍比較・教材の購入意図を個別確認。
- Competitor references (prior research, recheck before production): https://www.youtube.com/watch?v=oq3U3kaLRx4

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文解釈 勉強法 | 210 | 2 | covered | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英文解釈 問題集 | 170 | 20 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |

## Grouped edge expansion — 2026-12-14

Scope: follow-up research for the previous five edge themes. All rows below have nonzero Google Ads historical volume (Dec 2025–Nov 2026; Japan/ja or US/en as above). Priority A/B is research priority, not predicted SEO ease. Organic competition is a qualitative cluster assessment, not paid competition or a complete localized Google ranking check. Sources are observed public search results, not evidence of absent features. Treat related variants as overlapping; do not sum volumes. Zero/missing-volume ideas omitted.

Use group IDs as the planning units. Each group maps to an existing or proposed hub; individual rows are query opportunities, not a mandate for individual pages. Preserve intentional noindex and Kindle paid material. Broad/high-volume meaning queries must satisfy basic translation intent before the distinctive exercise. No pages published in this research pass.

### E-01 | 英文解釈は本当に必要か

- Priority: A
- Destination: /blog/eibun-kaishaku-how-to/
- Edge: 反論を入口にして、短い実演で必要な人・不要な人を分ける。TOEIC/共通テスト/大学別は独立した証拠がない限り同じページの節にする。
- Organic competition: 中〜高、関連する読解診断は塾も提供。『いらない』個別の順位は未取得。
- Competitor/own-site evidence (2026-12-14): https://www.e-yobi.com/e-yobi/e-yobi-blog/7145/
- Next gate: 自作の3問で語彙・構文・推論の誤答を分ける。既存問題へ。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文解釈 いらない 人 | 70 | 0 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英文解釈 いらない 共通テスト | 20 | 0 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| toeic 英文解釈 いらない | 30 | 0 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英文解釈 いらない 知恵袋 | 20 | 0 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 早稲田 英文解釈 いらない | 20 | 0 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 東大 英文解釈 いらない | 10 | 0 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |

### E-02 | 読めるのに解けない・頭に残らない

- Priority: A
- Destination: /reading/ + /blog/english-long-reading-method/
- Edge: 既存短文診断に、短い段落と設問を追加し、構文・段落の要旨・根拠選択のどこで失点するか分離する。記憶・集中の問題を英語力だけに帰さない。
- Organic competition: 高。塾記事は既に原因分類、同一英文での比較、設問処理まで説明。実際の採点体験で比較する。
- Competitor/own-site evidence (2026-12-14): https://www.e-yobi.com/e-yobi/e-yobi-blog/7145/ ; https://katsu-juku.jp/20260913_3391 ; https://fast-up.jp/blog/1234
- Next gate: 既存演習の短文と段落問題の量を確認。診断後に別問題へ進めることを試す。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英語 長文 読めるのに 解けない | 20 | 1 | covered | [/blog/english-long-reading-method/](https://en.kokeniwa.net/blog/english-long-reading-method/) |
| 英語 長文 単語はわかる | 10 | 0 | review | [/blog/english-long-reading-method/](https://en.kokeniwa.net/blog/english-long-reading-method/) |
| 英文 読んでも 頭に入らない | 10 | 0 | review | [/blog/english-long-reading-method/](https://en.kokeniwa.net/blog/english-long-reading-method/) |
| 英語 長文 スラッシュ リーディング | 30 | 11 | covered | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英語 主語 見つけ方 | 20 | 0 | covered | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英語 動詞 見つけ方 | 10 | 0 | covered | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |
| 英語 二重否定 例文 | 20 | 0 | review | [/reading/category/negation/](https://en.kokeniwa.net/reading/category/negation/) |
| 部分否定 全否定 違い | 10 | 0 | review | [/reading/category/negation/](https://en.kokeniwa.net/reading/category/negation/) |

### E-03 | 皮肉の解読：褒められたのか嫌味か

- Priority: B
- Destination: /reading/category/tone-irony/ + /blog/phrasal-verbs-and-idioms/
- Edge: 同じ英語発話を成功時/失敗時に置き、文字通りの評価と意図を答えさせる。音声・状況・相手を変える。実在映画台詞の転載ではなく自作会話。
- Organic competition: 高。映画フレーズ41選やビジネス英語の例文が既にある。フレーズ集では競争しない。
- Competitor/own-site evidence (2026-12-14): https://www.haradaeigo.com/movie/phrases/theme/sarcasm/ ; https://www.hitachi-systems.com/report/specialist/business-english/13/index.html
- Next gate: 一問の解説だけでなく未知の文脈への転移を確認する。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英語 皮肉 一覧 | 90 | 0 | review | [/reading/category/tone-irony/](https://en.kokeniwa.net/reading/category/tone-irony/) |
| 英語 皮肉 ジョーク | 260 | 0 | review | [/reading/category/tone-irony/](https://en.kokeniwa.net/reading/category/tone-irony/) |
| 英語 皮肉 名言 | 20 | 0 | review | [/reading/category/tone-irony/](https://en.kokeniwa.net/reading/category/tone-irony/) |
| 英語 皮肉 フレーズ | 170 | 0 | review | [/reading/category/tone-irony/](https://en.kokeniwa.net/reading/category/tone-irony/) |

### E-04 | 原則・例外・適用範囲を反転させる語

- Priority: A
- Destination: /blog/legal-english-contract-terms/ → 条件表現の比較演習（候補）
- Edge: 一般的な意味を先に答え、架空契約文で条件を差し替え、どの事実が必要かを選ぶ。各用語の例文と比較ハブをつなぐ。
- Organic competition: 高。専門家解説が存在する。個別語の順位未精査。
- Competitor/own-site evidence (2026-12-14): https://www.mkikuchi-law.com/category/1850518.html
- Next gate: 契約学習の意図と一般翻訳意図を切り分け、個別法的結論を出さない。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| notwithstanding anything to the contrary 意味 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| unless otherwise specified 意味 | 30 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| provided however that 意味 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| subject to change 意味 | 170 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| subject to approval 意味 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| in the event that 意味 | 40 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| insofar as 意味 | 260 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| to the extent that 意味 | 140 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| as applicable 意味 | 70 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| as the case may be 意味 | 40 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |

### E-05 | 契約書内の参照先・根拠を追う

- Priority: A
- Destination: /blog/legal-english-contract-terms/ → 参照語比較（候補）
- Edge: herein/hereof/thereof等を短い2条の契約で解き、何を指しているか色分け。in accordance with/pursuant toは根拠の違いを文脈別に扱う。
- Organic competition: 高。弁護士Q&Aに実際の条文例と訳がある。辞書で競わない。
- Competitor/own-site evidence (2026-12-14): https://www.english-contract.jp/faq/detail/post_4517/ ; https://www.mkikuchi-law.com/category/1850518.html
- Next gate: 参照先を正答できる問題を用意。対象・根拠の曖昧さを無理に一意化しない。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| in accordance with 意味 | 880 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| pursuant to 意味 | 390 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| herein 意味 | 260 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| hereof 意味 | 40 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| thereof 意味 | 320 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| therein 意味 | 110 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| hereunder 意味 | 50 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| for and on behalf of 意味 | 50 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |

### E-06 | 契約の前提・みなし・義務・補償

- Priority: A
- Destination: /blog/legal-english-contract-terms/ → 役割別演習（候補）
- Edge: whereasは前文と義務条項を区別、deemedは事実と扱いの差、shall notは否定の範囲、indemnify/hold harmlessは文中の主体と対象を読む。一般英語の意味も先に答える。
- Organic competition: 高。Whereas条項の弁護士解説が存在。法律解釈を競わず読解教育で検証。
- Competitor/own-site evidence (2026-12-14): https://www.english-contract.jp/faq/detail/post_4509/ ; https://www.mkikuchi-law.com/category/1850518.html
- Next gate: 各語は別の意図が成立する場合のみページ化。法的効力・翻訳の保証なし。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| whereas 意味 | 4400 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| deemed 意味 | 880 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| deem 意味 契約書 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| shall 意味 契約書 | 10 | 0 | covered | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| shall not 意味 | 170 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| including but not limited to 意味 | 40 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| reasonable efforts 意味 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| material breach 意味 | 20 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| hold harmless 意味 | 40 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| indemnify 意味 | 1000 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |

### E-07 | USCPAの英語力不安を分解する

- Priority: A (existing qualification-anxiety research reorganized; no new demand measurement)
- Destination: /blog/accounting-english-basics/ → independent diagnostic article.
- Edge: distinguish reading the instruction, understanding accounting terminology, and applying the accounting concept. Compare original English and Japanese versions of the same task; no predicted pass rate or TOEIC cutoff.
- Competitor check: https://www.abitus.co.jp/column_voice/uscpa/interview03.html ; https://kairo-ai.jp/uscpa/blog/uscpa-english-skills
- Official reference: https://www.aicpa-cima.com/resources/article/find-answers-to-frequently-asked-questions-about-cpa-exam ; https://www.aicpa-cima.com/resources/article/learn-what-is-tested-on-the-cpa-exam
- Demand values carried forward from 資格不安の自己診断 above (2025-12/2026-11). Paid-ad competition is not organic difficulty. Do not duplicate broad accounting vocabulary articles.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| uscpa 英語できない | 90 | 34 |
| uscpa 英語力 ゼロ | 30 | 32 |
| uscpa 英語レベル | 30 | 26 |
| uscpa 英語 苦手 | 10 | 29 |

### E-08 | 会計英語の仕訳・発生時点を実際に読む

- Priority: A (existing qualification-anxiety stock, accounting mechanics split from E-07)
- Destination: /blog/accounting-journal-entries-english/ → targeted practice guide.
- Edge: distinguish debit/credit from cash movement and bank statement perspective using original T-account and error-correction examples. Accrual has a separate search intent.
- Reference: https://openstax.org/books/principles-financial-accounting/pages/3-1-describe-principles-assumptions-and-concepts-of-accounting-and-their-relationship-to-financial-statements
- Existing demand only; no fresh demand measurement. Avoid duplicating the general journal-entry overview.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| debit credit 覚え方 | 20 | 2 |
| accrual 意味 会計 | 20 | 0 |

### E-09 | 英検準1級の語彙診断

- Priority: P2 (existing eiken stock regrouped; no new demand measurement)
- Destination: /blog/eiken-pre1-vocabulary-test/ → /training/eiken-pre1/
- Edge: original context-based questions, distinct distractor explanations and transfer practice; do not reproduce paid materials or claim a calibrated score.
- Organic competition: high; the original eiken section records free quizzes and practice services. Do not interpret paid-ad competition as organic difficulty.
- Source: existing eiken rows above; official format https://www.eiken.or.jp/eiken/exam/grade_p1/solutions.html

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英検準1級 単語 テスト | 880 | 4 |
| 英検準1級 単語 クイズ | 210 | 1 |

### E-10 | 分詞構文の誤読診断

- Priority: P2 (existing stock regrouped)
- Destination: /blog/english-participle-clause-exercises/
- Edge: 主語・能動受動・時間関係・文脈の切り分け。独自演習で誤りを検出し、英文解釈教材へ接続。既存syntax行の再分類であり、新規需要測定なし。

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 分詞構文 問題 | 210 | 0 |

### E-11 | 関係代名詞の格・節境界の診断

- Priority: P2 (existing stock regrouped; no new demand measurement)
- Destination: /blog/english-relative-pronoun-exercises/
- Edge: 文法の誤読診断・独自演習・関連読解教材への接続。一般的な問題一覧ではなく、構造と意味を比較する。

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 関係代名詞 問題 | 880 | 0 |

### E-12 | 仮定法の時間関係・現実性の診断

- Priority: P2 (existing stock regrouped; no new demand measurement)
- Destination: /blog/english-conditional-exercises/
- Edge: 文脈と構造を区別する誤答診断・独自演習・既存読解教材への接続。

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英語 仮定法 問題 | 70 | 0 |

### E-13 | 英文解釈の総合診断

- Priority: P2 (existing reading stock regrouped; no new demand measurement)
- Destination: /blog/english-sentence-parsing-exercises/
- Edge: 構文名を事前に示さない総合診断と、誤答から個別教材への導線。

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英文解釈 問題 | 210 | 1 |
| 英文解釈 問題 無料 | 20 | 1 |

### E-14 | 長文読解の実戦・根拠照合

- Priority: P2 (existing reading stock regrouped; no new demand measurement)
- Destination: /blog/english-long-reading-practice/ → /reading/
- Edge: 文章全体の理解を求める無料長文演習。事実の照合・複数段落の統合・主張の限界・推論と事実の区別を、二つの自作長文と根拠箇所付きの設問で練習する。総合構文診断（E-13）とは目的を分ける。
- Competitor check (2026-12-14): https://juken-supportnav.com/english_chobun_part1/ ; https://school-plus.org/library/kou-en/chobun/ . Multiple free passages with translations and explanations already exist. Do not claim a market gap; emphasize explicit evidence and tempting but unsupported inferences.
- Source: original reading baseline, no new volume observation. Paid-ad competition is not organic difficulty.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英語 長文 問題 無料 | 140 | 5 |

### E-15 | 英文契約書を複数条項横断で読む

- Priority: P2 (existing legal stock regrouped; no new demand measurement).
- Destination: /blog/english-contract-reading-practice/
- Edge: 単語集や条項の一般的な説明ではなく、定義・義務・検収・支払・通知・別紙の関係を一つの架空契約で追う。事実関係の変更に応じて結論を再計算する語学演習。個別契約への法的助言や雛形の提供ではない。
- Competitor/reference check (2026-12-14): https://biz.moneyforward.com/contract/basic/28628/ ; https://clairlaw.jp/qa/contract/english/definitions-1.html ; https://www.gov.uk/government/collections/model-services-contract . Existing explanations cover structure and definitions. Distinct task: independently solve cross-clause reading questions.
- Source: legal baseline above. Paid-ad competition is not organic difficulty.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英文契約書 読み方 | 40 | 57 |

### E-16 | 句動詞を目的と語順から引く実用一覧

- Priority: P2 (existing idiom stock regrouped; no new demand measurement).
- Destination: /blog/english-phrasal-verbs-list/
- Edge: 量で競う一覧ではなく、会議・調査・依頼・障害対応・引継ぎで混同される句動詞を選び、意味と目的語位置をセットで示す。既存の覚え方記事と区別。全カードや有料例文を公開しない。
- Competitor evidence: https://motitown.com/vocabulary/theme/phrasal-verbs/ ; https://www.haniseoul.com/ja/blogs/english-phrasal-verbs-list . 97語・115語一覧と語順解説があるため、意思決定別の最小対・誤用修正・独自練習で差別化。
- Grammar sources: https://dictionary.cambridge.org/uk/grammar/british-grammar/phrasal-verbs ; https://learnenglish.britishcouncil.org/free-resources/grammar/c1/word-order-phrasal-verbs

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英語 句動詞 一覧 | 320 | 6 |
| 英語 句動詞 | 720 | 12 |

### E-17 | 勘定科目の日英対応と取引前後の残高

- Priority: P2 (existing accounting stock regrouped; no new demand measurement).
- Destination: /blog/accounting-account-titles-english/
- Edge: BS/PLの対訳表を提供し、同じ取引を売手・買手から読み分ける。科目名・現金移動・収益費用の認識時点を分離した独自ミニ決算書と演習。基準差・会社別の表示差に注意。既存の会計用語総論と仕訳記事に接続。
- Competitors: https://www.freee.co.jp/kb/kb-journal/journal-english/ ; https://yunokiryu.net/guide/english/account-title-english-list/
- Reference: https://www.sec.gov/Archives/edgar/data/1023313/000119312526105114/R2.htm ; https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 勘定科目 英語 一覧 | 110 | 2 |

### E-18 | 英語イディオムの会話機能別一覧
- Priority: P2 (existing idiom stock; no new demand measurement).
- Destination: /blog/english-idioms-list/
- Edge: 意味一覧だけでなく、聞き手がどのように応答すべきか、発言から何が確定しないかを対話で理解する。既存の面白いイディオム・熟語クイズ・句動詞一覧とは役割を分ける。
- Competitors: https://okuzeka.com/ja/tools/idioms ; https://www.haradaeigo.com/kyoyo-idioms/ ; https://getfluently.app/ja/blog/english-idioms-for-conversation
- References: Cambridge Dictionary (individual idiom entries). No frequency ranking or reproduction of paid book material.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英語 イディオム 一覧 | 880 | 4 |
| 英語 イディオム | 1900 | 5 |

### E-19 | 空耳から単語境界を聞き直す
- Priority: B (existing stock; no new volume measurement).
- Destination: /blog/funny-english-mishearings/
- Edge: 日本語に似る音を使った独自の言葉遊びと英語内の単語境界の対照、端末依存の音声合成で先に聞いてから答えを確認。実測の聞き間違いとは区別し、歌詞・番組素材は転載しない。
- Organic competition: https://pintotimes.jp/trivia/0578/ ; https://gizmiration.com/g-soramimi/ ; https://www.naiway.jp/topics/t120/
- Sources: https://www.frontiersin.org/journals/communication/articles/10.3389/fcomm.2022.780279/full ; https://www.teachingenglish.org.uk/professional-development/teachers/knowing-subject/connected-speech-part-1

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英語 空耳 面白い | 50 | 0 |

### E-20 | USCPA英単語帳：設問の指示と会計判断をつなぐ
- Priority: P2 (existing stock; no new demand measurement).
- Destination: /blog/uscpa-vocabulary-list/
- Edge: 科目別の用語と設問の指示を対にし、似た会計概念を区別する独自例文と練習。既存の英語力診断・勘定科目一覧とは役割を分離する。公式問題・有料教材の転載なし。
- Competitor: https://kairo-ai.jp/uscpa/blog/uscpa-vocabulary
- Sources: https://www.aicpa-cima.com/resources/article/learn-what-is-tested-on-the-cpa-exam ; https://pcaobus.org/oversight/standards/auditing-standards/details/as1105 ; https://www.irs.gov/credits-and-deductions-for-individuals

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| USCPA 単語帳 | 70 | 31 |
| USCPA 英単語 | 70 | 14 |

### E-21 | 英検準1級を目指す語彙の対比・想起
- Destination: /blog/eiken-pre1-vocabulary-list/
- Edge: 既存の語彙診断と分け、社会的な話題に使える近義語・語法の対比から想起する無料ミニ単語帳。出題頻度の主張や公式語彙リストの転載はしない。
- Competitors: https://www.eigo-duke.com/tango/eikenjun1.html ; https://ccn.jp/english/online/eiken-kyozai/eiken-pre1/tango-ichiran/
- Source: https://www.eiken.or.jp/eiken/exam/grade_p1/solutions.html

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| 英検準1級 単語 一覧 | 390 | 3 |
| 英検準1級 単語 覚え方 | 90 | 11 |

### E-22 | notwithstandingの譲歩と契約上の優先関係
- Destination: /blog/notwithstanding-meaning/
- Edge: 一般英語の前置・後置・副詞用法と契約上の例外範囲を別々に扱う。subject-to-meaningから専用KWを移管し、相互リンクする。
- Original stock metrics; no new search-volume measurement.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| notwithstanding 意味 | 880 | 0 |
| notwithstanding 契約書 | 10 | 0 |
| notwithstanding anything to the contrary 意味 | 10 | 0 |

### E-23 | to the extent：条件と適用範囲
- Destination: /blog/to-the-extent-meaning/
- Edge: 金額・対象・法令許容範囲と単純な条件を区別。既存subject toから対象KWを移管。
- Original stock metrics; no new search-volume measurement.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| to the extent 意味 | 320 | 0 |
| to the extent that 意味 | 140 | 0 |

### E-24 | 条件と義務の読み分け
- Destination: /blog/provided-that-meaning/
- Dedicated search intent; move keyword ownership from subject-to-meaning. Existing stock metrics, not a new measurement.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| provided that 意味 | 1300 | 0 |

### E-25 | 変更可能性・通知・確定状況を区別
- Destination: /blog/subject-to-change-meaning/
- Existing stock metrics; dedicated search intent.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| subject to change 意味 | 170 | 0 |

### E-26 | 文書・場所・論点の参照先を特定
- Destination: /blog/therein-meaning/
- Existing stock metrics; no new volume measurement.

| Keyword | Monthly searches | Ads competition |
|---|---:|---:|
| therein 意味 | 110 | 0 |

### Planning cautions

- Fan terms fujoshi/doujin and sugoi/demon/daijoubu/whereas have large demand but broad intent, strong incumbents, and unproven conversion; do not automatically prioritize them over specific tasks.
- Commercial ita bag variants with strong retail intent are not default article targets; target fit/layout queries using existing tools.
- Avoid copying competitor article structure, copyrighted manga panels or paid Kindle examples. Use original examples and evidence-backed definitions.
- No new keyword database write; this repository is the canonical stock.

## Evidence-first keyword stock — 2026-12-14

Purpose: prioritize queries for which original, inspectable learning resources or real-world evidence deliver material value beyond generated prose. This is an editorial quality hypothesis, not a measured AI-classification or Google-ranking probability. Google guidance: https://developers.google.com/search/docs/fundamentals/using-gen-ai-content/ . Demand: Google Ads historical proxy, Dec 2025–Nov 2026, Japan/ja. Ads competition is not SEO difficulty. Organic competition labels below are cluster-level observations or explicitly unverified. Do not add volumes of close variants. No page creation is authorized by this list alone.

Audience hypotheses: english-restart-consumer v0.1 r1; workplace-reading-consumer v0.1 r1; qualification-investment-consumer v0.1 r1; search demand measured independently. Production gate: identify actual sources/rights, inspect existing page, specify original artifact, verify factual/educational correctness and usability; if these cannot be delivered, do not produce an article. Never claim first-hand experience or tests not actually performed. Prefer substantive upgrades of existing canonical pages. For an unassigned group, related rows are not individual page mandates.

### Q-E01 | 難文を実際に解く・誤読箇所を確かめる

- Organic competition: High: free entrance-exam exercises already exist (https://www.kokonyushieigokyozai.com/英文解釈特訓/); individual query rankings unverified.
- Required original deliverable / release gate: 自作難文の構造・誤訳選択・解答根拠をセットにする。既存長文カテゴリを拡張し、有料例文は使わない。PDFは実際に印刷検証したもののみ。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文解釈 難問 | 50 | 4 | review | [/reading/](https://en.kokeniwa.net/reading/) |
| 英文解釈 例文 | 50 | 0 | review | [/reading/](https://en.kokeniwa.net/reading/) |
| 英語 構文 例文 | 10 | 0 | review | [/reading/](https://en.kokeniwa.net/reading/) |
| 英語 長文 問題 pdf | 50 | 4 | review | [/reading/](https://en.kokeniwa.net/reading/) |
| 英語 長文 プリント | 50 | 0 | review | [/reading/](https://en.kokeniwa.net/reading/) |
| 英語 長文 問題集 無料 | 110 | 7 | review | [/reading/](https://en.kokeniwa.net/reading/) |

### Q-E02 | 文型・構造を自力で判定する

- Organic competition: Unverified: exact SERPs not sampled; tools and worksheets require separate intent checks.
- Required original deliverable / release gate: 同一英文に対する誤った係り受けと正しい係り受けを提示し、段階開示・採点・転移問題を実装。解析ツール需要は実際に動作する場合だけ対象。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英語 構文 一覧 pdf | 260 | 3 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| 英語 構文解析 サイト | 30 | 0 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| 英文 構造 分析 | 50 | 0 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| 英語 構文解析 ツール | 10 | 4 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| 英語 文型 問題 | 320 | 0 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| 英語 文型 クイズ | 20 | 0 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| 英語 文型 問題 pdf | 90 | 4 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| svoc 問題 | 70 | 0 | review | [/blog/english-sentence-structure/](https://en.kokeniwa.net/blog/english-sentence-structure/) |
| 英語 比較 問題 | 70 | 0 | review | [/reading/category/comparison/](https://en.kokeniwa.net/reading/category/comparison/) |
| 英語 長文 スラッシュ | 170 | 4 | review | [/blog/eibun-kaishaku-how-to/](https://en.kokeniwa.net/blog/eibun-kaishaku-how-to/) |

### Q-E03 | 実物の英文財務諸表を読み解く

- Organic competition: High: specialist guides already cover BS/PL/CF (https://uscpa.prism-ai.jp/financial-statements-english/). Official source starting point: https://www.sec.gov/about/reports-publications/beginners-guide-financial-statements
- Required original deliverable / release gate: SEC等の原文の会社・年度・項目を特定し、数字と注記の対応を読解する独自設問を作る。翻訳用語表だけでは不可。投資助言・会計判断は対象外。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文 財務諸表 読み方 | 10 | 0 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| 英文 決算書 読み方 | 10 | 12 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| 英文 決算書 | 10 | 0 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |
| 英語 決算書 | 480 | 1 | review | [/blog/accounting-english-basics/](https://en.kokeniwa.net/blog/accounting-english-basics/) |

### Q-E04 | 資格試験の設問を自力で読む

- Organic competition: High: official AICPA sample test exists https://www.aicpa-cima.com/resources/article/get-familiar-with-the-cpa-exam-by-practicing-with-our-sample-tests ; exact rankings unverified.
- Required original deliverable / release gate: 公式サンプルへのリンクと、独自の練習設問で会計知識不足と英文の条件読み違いを分ける。実際の試験問題・Kindle限定素材の転載不可。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| uscpa サンプル問題 | 10 | 7 | review | [/blog/accounting-journal-entries-english/](https://en.kokeniwa.net/blog/accounting-journal-entries-english/) |
| 英文会計 問題 | 10 | 0 | review | [/blog/accounting-journal-entries-english/](https://en.kokeniwa.net/blog/accounting-journal-entries-english/) |
| 英検準1級 語彙問題 | 260 | 12 | review | [/blog/eiken-pre1-vocabulary-study/](https://en.kokeniwa.net/blog/eiken-pre1-vocabulary-study/) |
| 英検準1級 大問1 | 110 | 1 | review | [/blog/eiken-pre1-vocabulary-study/](https://en.kokeniwa.net/blog/eiken-pre1-vocabulary-study/) |

### Q-E05 | 契約文の構造と条項の読み方

- Organic competition: Unverified exact SERPs; template/download and language-learning intentions differ.
- Required original deliverable / release gate: 教育用の架空契約書の構造を図解し、条件を変えたときの読解の違いを示す。実用ひな形を提供できない場合はテンプレート意図を狙わない。個別契約の法的判断はしない。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| 英文契約書 サンプル | 50 | 7 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| 英文契約書 ひな形 | 10 | 33 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| nda 英語 ひな形 | 10 | 0 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |
| 英文契約書 秘密保持 | 10 | 19 | review | [/blog/legal-english-contract-terms/](https://en.kokeniwa.net/blog/legal-english-contract-terms/) |


## Existing articles without covered stock keywords

The following legacy articles already existed on 2026-12-14. Their target queries may be outside this research stock, or precise coverage still needs review. They are **not** new article candidates. Check them before choosing any keyword. When a covered keyword is assigned, remove the corresponding exception. New non-SEO articles require an explicit per-file explanation here; new SEO articles must instead be linked to a covered keyword in this stock.

- `content/blog/eiken-pre1-vocabulary.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/english-dictation-method.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/english-extensive-reading.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/english-listening-practice.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/english-news-reading-method.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/english-sentence-structure.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/how-to-memorize-english-words.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/how-to-use-this-site.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/inanimate-subject.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/legal-english-first-steps.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/sentence-parsing-how-to.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/why-sentence-parsing-matters.md` — legacy article; no confirmed covered stock keyword yet.
