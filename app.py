import streamlit as st
import requests

st.set_page_config(page_title="My Private AI", page_icon="🤖", layout="centered")

st.markdown("<h1 style='text-align: center; color: red;'>WORM GPT V2</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>مساعدك الشخصي المحمي</p>", unsafe_allow_html=True)

def check_password():
    def password_entered():
        if st.session_state["password"] == st.secrets.get("APP_PASSWORD", "123456"):
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("🔒 أدخل كلمة المرور:", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("🔒 أدخل كلمة المرور:", type="password", on_change=password_entered, key="password")
        st.error("❌ كلمة المرور غير صحيحة")
        return False
    return True

if check_password():
    st.success("✅ تم تسجيل الدخول بنجاح!")
    st.divider()

    API_KEY = st.secrets.get("OPENROUTER_API_KEY")
    MODEL = "openrouter/free"

    if not API_KEY:
        st.error("⚠️ خطأ: لم يتم العثور على مفتاح API.")
        st.stop()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("اكتب رسالتك هنا..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            message_placeholder.markdown("*(يفكر...)*")
            
            try:
                response = requests.post(
                    url="https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
                    json={"model": MODEL, "messages": st.session_state.messages},
                    timeout=30
                )
                
                if response.status_code == 200:
                    full_response = response.json()['choices'][0]['message']['content']
                    message_placeholder.markdown(full_response)
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                else:
                    message_placeholder.error(f"خطأ: {response.text}")
                    st.session_state.messages.pop()
            except Exception as e:
                message_placeholder.error(f"حدث خطأ في الاتصال: {e}")
                st.session_state.messages.pop()
