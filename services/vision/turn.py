import streamlit as st

# Free Google STUN server: enough on your own laptop
GOOGLE_STUN = {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}


# Asks Twilio for TURN server details, cached for an hour
# (this code runs 4 times a second, so we must not call Twilio every time).
@st.cache_data(ttl=3600, show_spinner=False)
def get_rtc_configuration():
    try:
        sid = st.secrets["TWILIO_ACCOUNT_SID"]
        token = st.secrets["TWILIO_AUTH_TOKEN"]
    except Exception:
        return GOOGLE_STUN   # no secrets (like on your laptop): plain STUN

    try:
        from twilio.rest import Client   # imported here so your laptop doesn't need it
        ice = Client(sid, token).tokens.create().ice_servers
        return {"iceServers": ice}
    except Exception:
        return GOOGLE_STUN