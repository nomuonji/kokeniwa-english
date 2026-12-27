---
title: 会計・経理の英語と英文決算書の読み方 — IFRS・US GAAPの用語を整理
date: 2026-07-27
updated: 2026-12-28
topic: 会計英語
description: Appleの2025年Form 10-Kを使い、英文決算書の年度・単位・損益・貸借・営業キャッシュフローを演習で確認。IFRS・US GAAPの会計英語も整理します。
---

「英語で経理をやることになった」「USCPAを受けたいが英語に自信がない」というとき、最初に押さえたいのは、**会計英語は一般英語より語彙の範囲を絞りやすい一方、基準や文脈によって呼び方が変わる**という点です。

財務諸表・注記・監査報告書には定型的な表現が多くあります。ただし、「どの会社でも同じ」「この日本語には必ずこの英語」というわけではありません。IFRS、US GAAP、監査基準、会社独自の表示によって表現が変わるため、**単語帳として覚えるだけでなく、どの文脈の用語かを確認する**のが安全です。

## 英文決算書の読み方を実際の開示で練習する

Apple の 2025 年度 Form 10-K を使います。[SEC の開示原文](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm)の印刷ページ 29、31、33 に、それぞれ損益、貸借、キャッシュフローの連結表があります。以下の数値はこの報告書の一部を読み取ったものです。最新年度の数値を示すものではありません。

まず表の見出しと単位を確認します。損益とキャッシュフローは **2025 年 9 月 27 日に終了した年度**の動き、貸借対照表は **同日現在**の残高です。以下の金額は米ドルの百万単位です。損益表の 1 株当たりの金額や株数には別の単位があるため、表の注記も確認してください。

### 読解問題

1. 損益表の 2025 年の売上高は 416,161、売上原価は 220,960 です。差額はいくらですか。原文ではどの項目を確認しますか。
2. 貸借対照表の資産合計は 359,241、負債合計は 285,508 です。残りの金額は何に当たりますか。
3. 純利益は 112,010、営業活動によるキャッシュフローは 111,482 です。差がある理由をキャッシュフロー計算書の調整項目から一つ探してください。

### 解答と原文の見方

1. 416,161 − 220,960 ＝ 195,201 です。損益表の `Gross margin` はこの表では金額で表示されています。比率を求める場合は、別に売上高で割る必要があります。
2. 359,241 − 285,508 ＝ 73,733 で、`Total shareholders’ equity` に当たります。貸借対照表では負債と株主資本の合計が資産合計と一致します。
3. `Depreciation and amortization` の 11,698 は、利益から営業キャッシュフローへ調整する際に加算されています。売上債権の増減など、ほかの調整もあるため、この項目だけで差額 528 を説明することはできません。

練習では、2024 年の列でも同じ項目を探し、期末残高と年間の変化を区別してみてください。表の基本的な役割は [SEC の財務諸表ガイド](https://www.sec.gov/about/reports-publications/beginners-guide-financial-statements)で確認できます。企業によって表題や表示項目は異なります。

## まず財務諸表の名前から

| 英語 | 日本語 | 主な文脈 | 注意点・例 |
| --- | --- | --- | --- |
| `statement of financial position` | 財政状態計算書 / 貸借対照表 | IFRSで一般的 | IAS 1で使われる正式名称。実務では `balance sheet` と呼ばれることもあります。 |
| `balance sheet` | 貸借対照表 | US GAAP・実務で広く使用 | 米国企業の開示でよく見かけます。 |
| `statement of profit or loss` | 損益計算書 | IFRS | IAS 1では利益又は損失を示す計算書として扱われます。 |
| `income statement` / `statement of operations` | 損益計算書 | US GAAP・米国企業で一般的 | 会社ごとにタイトルが異なることがあります。 |
| `statement of cash flows` | キャッシュ・フロー計算書 | 共通 | IFRS・US GAAPの双方で一般的な名称です。 |
| `statement of changes in equity` | 持分変動計算書 | IFRS | 米国企業では `statement of stockholders' equity` などの名称も使われます。 |
| `notes to the financial statements` | 財務諸表注記 | 共通 | 会計方針、見積り、内訳などを確認する重要部分です。 |

IFRSの表示名称は、IAS 1の公式ページで確認できます。

- IFRS Foundation: https://www.ifrs.org/issued-standards/list-of-standards/ias-1-presentation-of-financial-statements/
- FASB standards: https://fasb.org/Page/PageContent?PageId=%2Fstaticpages%2Fstandards.html

## 頻出の勘定科目を「基準差つき」で見る

| 英語 | 日本語 | IFRS・US GAAP・共通 | 注意点または例 |
| --- | --- | --- | --- |
| `accounts receivable` | 売掛金 | 共通 | 顧客に対する営業債権。 |
| `accounts payable` | 買掛金 | 共通 | 仕入先に対する営業債務。 |
| `inventory` | 棚卸資産 | 共通 | 測定ルールの細部は基準差があります。 |
| `property, plant and equipment` | 有形固定資産 | 共通 | 略して `PP&E` と書かれることがあります。 |
| `goodwill` | のれん | 共通 | 認識後の会計処理にはIFRSとUS GAAPで差があります。 |
| `retained earnings` | 利益剰余金 | 共通 | 株主持分・資本の表示内で使われます。 |
| `revenue` | 収益 | 共通 | 最も広い表現。 |
| `sales` | 売上高 | 共通だが業種依存 | 小売・製造などで使われやすく、`revenue` と完全な同義ではありません。 |
| `provision` | 引当金 / 引当 | IFRSで重要 | IFRSでは不確実性のある負債を表す用語。US GAAPでは同じ概念を常に `provision` と呼ぶわけではありません。 |

特に `provision` は要注意です。IFRSでは「時期または金額が不確実な負債」という技術的な意味があります。一方、米国企業の開示では `provision for income taxes` や `provision for credit losses` のように「費用・引当の計上額」という文脈でも使われます。日本語訳だけを見て一対一対応させないほうが安全です。

## 一般英語と意味がずれる動詞

実務で読み書きするときは、科目名より動詞で止まりやすいことがあります。

- `recognize` — 認識する（`revenue recognition` 収益認識）
- `accrue` — 発生主義で計上する、見越計上する
- `defer` — 繰り延べる
- `capitalize` — 資産計上する
- `expense` — 費用処理する
- `depreciate` — 有形資産を減価償却する
- `amortize` — 無形資産などを償却する
- `impair` — 減損する
- `reconcile` — 照合する
- `disclose` — 開示する
- `restate` — 修正再表示する

たとえば `These costs were capitalized.` は「これらのコストは大文字にされた」ではなく、「資産計上された」という意味です。

## 監査意見は会計基準ではなく監査基準の用語

監査報告書の用語は、IFRS/US GAAPそのものではなく、適用される監査基準によって表現が変わります。

- `material misstatement` — 重要な虚偽表示
- `reasonable assurance` — 合理的な保証
- `internal control over financial reporting` — 財務報告に係る内部統制
- `substantive procedures` — 実証手続
- `audit evidence` — 監査証拠
- `going concern` — 継続企業の前提
- `qualified opinion` — 限定付適正意見
- `adverse opinion` — 不適正意見
- `disclaimer of opinion` — 意見不表明

「適正意見」は、国際監査基準系では `unmodified opinion`、米国の監査実務では `unqualified opinion` という表現を見かけます。どちらか一方を唯一の訳として覚えるのではなく、**どの監査基準・報告書を読んでいるか**を確認してください。

## 経理の現場で使う言い回し

- `month-end close` / `year-end close` — 月次決算・年次決算
- `journal entry` — 仕訳
- `trial balance` — 試算表
- `variance analysis` — 差異分析
- `write off` — 償却する、貸倒処理する
- `book` — 計上する（例: `We booked the expense in June.`）

これらは会計基準の正式用語というより、実務メールや会話で頻繁に出る表現です。

## USCPAで必要になる英語の処理

USCPA対策では、TOEICの点数だけでなく次の処理ができるかを確認したほうが実用的です。

1. **会計用語を英語のまま識別できる**
2. **長い条件文の主節・例外・数量条件を追える**
3. **同じ日本語でも基準によって英語表現が違うと気づける**

会計語彙は範囲を区切って学べますが、すべてを一対一で暗記できるわけではありません。用語カードでは「英語→日本語」だけでなく、短い注記や財務諸表の一文で意味を確認すると、基準差を吸収しやすくなります。

### USCPAは英語ができないと無理？ 3問で読みづらさを調べる

NASBAの受験案内では、試験は英語で実施されます。英語に不安があるときは、TOEICの点数だけで判断せず、会計知識・用語・条件文のどこで止まるかを確認しましょう。以下は読み方を確かめる自作問題です。合否や受験資格を判定するものではありません。

まず英語のまま「何を聞いているか」を日本語で言い直し、答えを考えます。止まったら、分からなかった語と条件を一つずつ書き出してください。

#### 問1　FAR・時点と期間

次の文で、3月31日に残る前払保険料はいくらですか。

> A company pays $1,200 on January 1 for insurance covering January through December. Assuming equal monthly expense, what prepaid insurance remains as of March 31?

#### 問2　AUD・証拠と結論

次の文から、棚卸資産の残高が誤っていると判明したと言えますか。

> The auditor could not obtain sufficient appropriate evidence about the inventory balance.

#### 問3　REG・必要条件

次は条件文を読むための架空のルールです。前年に支払った費用について、この条件で控除を請求できますか。

> For this question, a taxpayer may claim a deduction only if the expense was paid in the current tax year.

### 解答と読み直す場所

1. **$900** です。月ごとの費用は $100、3か月分は $300 です。残高を尋ねる `as of March 31` と、3か月間の費用を尋ねる `for the three months ended March 31` を区別します。
2. **この文だけでは言えません。** 必要な監査証拠を得られなかったという内容です。残高に重要な虚偽表示があると確定した、とは書かれていません。
3. **請求できません。** `only if` は後ろの条件が必要だと示します。当年に支払った場合でも、この一文だけで他の要件まで満たすとは言えません。この設問は実際の米国税法の説明ではありません。

### 間違えた理由に合わせて復習する

- 日本語に言い直せても計算や判断で止まったら、該当する会計・監査の論点を先に復習します。FARなら保険料の支払日と費用化する月を線に置き、残高を計算し直します。
- `prepaid` や `evidence` の意味で止まったら、用語を例文で確認します。覚え直した後、同じ文を見ずに何を尋ねていたか説明してみましょう。
- `as of` や `only if` を読み落としたら、日付・条件・否定に印を付け、主節と分けて読みます。次の問題でも条件を言い直せるか試してください。

試験画面の形式は[AICPAの公式サンプル](https://www.aicpa-cima.com/resources/article/get-familiar-with-the-cpa-exam-by-practicing-with-our-sample-tests)で確認できます。公式サンプルは採点されず、受験準備が整ったかを判定するものでもありません。出題範囲は[CPA Exam Blueprints](https://www.aicpa-cima.com/resources/article/learn-what-is-tested-on-the-cpa-exam)で確認してください。英語での実施については[NASBAの受験案内](https://nasba.org/wp-content/uploads/2026/09/CPA-Exam-Candidate-Guide-09212026.pdf)を参照しています。

用語自体で止まる場合は [USCPA英単語](/vocab/uscpa/) で確認し、英文の条件で止まる場合は [英文解釈トレーニング](/reading/) に進めます。

USCPAの受験自体を検討している場合は、[受験資格・必要単位と日本受験の予算](/blog/uscpa-eligibility-cost/)で、確認する書類と費用を整理できます。

## 練習に使えるもの

- [USCPA英単語](/vocab/uscpa/) — 科目別に整理した語彙カード
- [英文解釈トレーニング](/reading/) — 長い一文の条件・修飾関係を取る練習
- [法律英単語](/vocab/legal/) — REGや契約まわりで重なる語彙

単語の**例文と対訳**をまとめて練習したい方には、[Kindle版『USCPA頻出英単語1000』の収録内容](/books/#book-uscpa)があります（Kindle Unlimited 対象、Anki用データの読者特典つき）。

毎日少しずつ触れたい方は、[Threadsでの配信](/sns/)も復習のきっかけとして使えます。
