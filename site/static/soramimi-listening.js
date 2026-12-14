(() => {
  "use strict";
  const lab = document.getElementById("soramimi-lab");
  if (!lab) return;
  const status = lab.querySelector("[data-speech-status]");
  let sequence = 0;
  lab.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button || !lab.contains(button)) return;
    if (!button.hasAttribute("data-stop-speech") && !button.dataset.say) return;
    const id = ++sequence;
    const synth = window.speechSynthesis;
    if (!synth || typeof window.SpeechSynthesisUtterance !== "function") {
      status.textContent = "この環境では音声を再生できません。解答欄から英文を確認してください。";
      return;
    }
    try {
      synth.cancel();
      if (button.hasAttribute("data-stop-speech")) {
        status.textContent = "停止しました。";
        return;
      }
      const utterance = new window.SpeechSynthesisUtterance(button.dataset.say);
      utterance.lang = "en-US";
      utterance.rate = Number(button.dataset.rate) === 0.75 ? 0.75 : 1;
      const voices = synth.getVoices();
      const voice = voices.find(v => v.lang.toLowerCase() === "en-us" && v.localService);
      if (voice) utterance.voice = voice;
      utterance.onstart = () => { if (id === sequence) status.textContent = "再生中。"; };
      utterance.onend = () => { if (id === sequence) status.textContent = "再生終了。"; };
      utterance.onerror = () => { if (id === sequence) status.textContent = "音声を再生できませんでした。解答欄から英文を確認してください。"; };
      status.textContent = "再生を開始しています。";
      synth.speak(utterance);
    } catch (_) {
      status.textContent = "音声を再生できませんでした。解答欄から英文を確認してください。";
    }
  });
})();
