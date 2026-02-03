import streamlit as st
import response as rp
from db import create_connection, create_table, insert_log, close_connection

st.set_page_config(page_title="VLM Chat", page_icon=":robot_face:", layout="wide")
st.title("VLM Chat")
st.write("Upload an image and ask a question")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "intro_msg" not in st.session_state:
    st.session_state.intro_msg = False
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None
if "db_connection" not in st.session_state:
    conn, cursor = create_connection()
    create_table(conn, cursor)
    st.session_state.db_conn = conn
    st.session_state.db_cursor = cursor


if not st.session_state.intro_msg:
    intro_msg = "I am a helpful chatbot to answer your questions about the uploaded image"
    st.session_state.intro_msg = True
    
for role, msg in st.session_state.chat_history:
    st.chat_message(role).markdown(msg)

with st.sidebar:
    st.text("Login to Hugging Face using your HF token before using the chatbot")
    hf_token = st.text_input("Hugging Face Token", type="password")
    hf_btn = st.button("Login")
    with st.expander("Model Selection"):
        use_local_model = st.checkbox("Use local model", value=False)

if hf_btn:
    login_result = rp.login_hf(hf_token)
    if login_result:
        st.session_state.logged_in = True
        st.success("Login successful")
    else:
        st.error("Failed to login")


if st.session_state.logged_in:
    image = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg"])
    st.session_state.uploaded_image = image
    query = st.chat_input("Ask a question about the image")

    if query:
        if st.session_state.uploaded_image is None:
            st.error("Please upload an image")
        else:
            st.chat_message("user").markdown(query)

            with st.spinner("Processing..."):
                # Convert chat history to a concatenated string 
                chat_history_str = "\n".join([f"{role}: {msg}" for role, msg in st.session_state.chat_history])
                
                if use_local_model:
                    response = rp.generate_response(image, query, True, chat_history_str)
                else:
                    print("calling api")
                    response = rp.generate_response(image, query, False, chat_history_str)
                
                # result = response.json()
                # output = result.get("response", "No response received")
                result = response
                output = result
            
            st.chat_message("assistant").markdown(output)

            # Add to history after successful response
            st.session_state.chat_history.append(("user", query))
            st.session_state.chat_history.append(("assistant", output))
            # print(st.session_state.chat_history)

            try:
                insert_log(st.session_state.db_conn, 
                st.session_state.db_cursor, 
                "hf-local" if use_local_model else "hf-inference", 
                query, output, chat_history_str)
            except Exception as e:
                st.error(f"Failed to insert log: {str(e)}")

