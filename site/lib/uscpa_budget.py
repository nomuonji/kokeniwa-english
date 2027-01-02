"""Private, client-side USCPA budget worksheet for the eligibility guide."""


def budget_worksheet():
    return """
<section class="note-box uscpa-budget" id="budget-worksheet" aria-labelledby="budget-heading">
  <h2 id="budget-heading">USCPA予算メモ</h2>
  <p>見積書や公式料金を入力すると、概算を計算できます。未確認の項目は空欄にし、
  かからないと確認できた項目は 0 と入力してください。未入力の項目がある間は入力済みの小計を通貨別に表示します。入力内容は送信・保存されません。</p>
  <div id="uscpa-budget-fields">
    <fieldset>
      <legend>講座の通常受講料を入力</legend>
      <p>2027年1月2日確認の公式表示額です。選ぶと講座・教材費だけが変わります。単位費用やその他の費用は見積もりに合わせて確認してください。</p>
      <button type="button" data-course-yen="713900" data-course-name="アビタス ライト" disabled>アビタス ライト 713,900円</button>
      <button type="button" data-course-yen="750200" data-course-name="アビタス ミドル" disabled>アビタス ミドル 750,200円</button>
      <button type="button" data-course-yen="859100" data-course-name="アビタス フル" disabled>アビタス フル 859,100円</button>
      <button type="button" data-course-yen="429000" data-course-name="CPA会計学院 レギュラー" disabled>CPA会計学院 レギュラー 429,000円</button>
      <p id="uscpa-budget-preset-status" aria-live="polite"></p>
    </fieldset>
    <fieldset>
      <legend>円で支払う費用</legend>
      <label>講座・教材費（円）<input name="course" type="number" min="0" max="1000000000" step="1" required></label>
      <label>追加単位の取得費（円）<input name="units" type="number" min="0" max="1000000000" step="1" required></label>
      <label>その他の費用（円）<input name="other" type="number" min="0" max="1000000000" step="1" required></label>
    </fieldset>
    <fieldset>
      <legend>米ドルで支払う費用</legend>
      <label>学歴評価費（ドル）<input name="evaluation" type="number" min="0" max="1000000000" step="0.01" required></label>
      <label>出願・試験料の合計（ドル）<input name="domestic" type="number" min="0" max="1000000000" step="0.01" required></label>
      <label>国際受験の追加料金・1回分（ドル）<input name="international" type="number" min="0" max="1000000000" step="0.01" value="390" required></label>
      <label>受験回数の合計<input name="attempts" type="number" min="4" max="100" step="1" value="4" required></label>
      <label>想定為替レート（1ドルあたりの円）<input name="rate" type="number" min="0.01" max="1000000" step="0.01" required></label>
    </fieldset>
    <p>講座に含まれる単位費用は重複して入力しないでください。再受験分の試験料は、出願・試験料の合計に加えてください。</p>
    <p><output id="uscpa-budget-result" aria-live="polite">円の費用に、ドルの費用の合計と為替レートを掛けた額を足します。</output></p>
    <button type="button" data-budget-reset disabled>入力をリセット</button>
  </div>
</section>
"""
