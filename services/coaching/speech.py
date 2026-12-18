import json
import uuid

import streamlit as st
import streamlit.components.v1 as components


# A tiny JavaScript program. The browser runs it and speaks the text.
# __TEXT__ and __ID__ are placeholders that Python fills in below.
_SPEAK_HTML = """
<script>
// __ID__
(function () {
  const text = __TEXT__;
  const log = (...a) => console.log("[Gymrat voice]", ...a);

  function say(win) {
    const synth = win.speechSynthesis;
    const Utter = win.SpeechSynthesisUtterance;

    log("voices available:", synth.getVoices().length);

    // Only stop the old sentence if something is actually playing
    if (synth.speaking || synth.pending) synth.cancel();

    const u = new Utter(text);
    u.lang = "en-US";
    u.rate = 1.0;
    u.pitch = 1.0;
    u.volume = 1.0;
    u.onstart = () => log("started:", text);
    u.onend = () => log("finished");
    u.onerror = (e) => log("ERROR:", e.error);

    // A tiny delay after cancel() makes Chrome more reliable.
    // win.setTimeout belongs to the main page, so it survives even if this
    // small hidden frame is removed by the next refresh.
    win.setTimeout(() => synth.speak(u), 80);
  }

  try {
    log("using the main page's voice");
    say(window.parent);
  } catch (e) {
    log("main page not reachable, using this frame's voice:", e);
    try { say(window); } catch (e2) { log("FAILED:", e2); }
  }
})();
</script>
"""


# Put a sentence in the "pending" slot. It is spoken at the end of the page run.
def queue_speech(text):
    if text:
        st.session_state["pending_speech"] = text


# Speak whatever is pending (if the voice switch is on), then empty the slot.
def speak_pending():
    text = st.session_state.pop("pending_speech", None)

    if text and st.session_state.get("voice_on", True):
        html = _SPEAK_HTML.replace("__TEXT__", json.dumps(text)).replace("__ID__", uuid.uuid4().hex)
        components.html(html, height=0)