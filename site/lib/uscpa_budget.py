"""Private, client-side USCPA budget worksheet for the eligibility guide."""


def budget_worksheet():
    return """
<section class="note-box uscpa-budget" id="budget-worksheet" aria-labelledby="budget-heading">
  <h2 id="budget-heading">USCPA予算メモ</h2>
  <p>見積書や公式料金を入力すると、概算を計算できます。未確認の項目は空欄にし、
  かからないと確認できた項目は 0 と入力してください。入力内容は送信・保存されません。</p>
  <form id="uscpa-budget-form" hidden>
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
    <p><output id="uscpa-budget-result" aria-live="polite">すべての項目を入力すると概算を表示します。</output></p>
    <button type="reset">入力をリセット</button>
  </form>
  <noscript><p>計算する場合は、円の費用と、ドルの費用の合計に為替レートを掛けた額を足してください。</p></noscript>
</section>
"""
