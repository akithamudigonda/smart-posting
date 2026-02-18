import streamlit as st
import pandas as pd
import os

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Smart Posting", layout="wide")

USER_FILE = "users.csv"

# ---------------- CSV SETUP ----------------
if not os.path.exists(USER_FILE):
    df = pd.DataFrame(columns=["Name", "DOB", "Email", "Password"])
    df.to_csv(USER_FILE, index=False)

# ---------------- SESSION STATE ----------------
if "page" not in st.session_state:
    st.session_state.page = "landing"

# ---------------- STYLES ----------------
def background_style():
    st.markdown("""
        <style>
        body {
            background: linear-gradient(120deg, #6a11cb, #2575fc);
        }
        .center-box {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 80vh;
        }
        .title-box {
            background: white;
            padding: 40px 80px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0px 10px 30px rgba(0,0,0,0.3);
        }
        .title-text {
            font-size: 48px;
            font-weight: 800;
            color: #2575fc;
        }
        </style>
    """, unsafe_allow_html=True)

# ---------------- LANDING PAGE ----------------
def landing_page():
    background_style()

    col1, col2, col3 = st.columns([1, 3, 1])

    with col1:
        if os.path.exists("assets/social.png"):
            st.image("assets/social.png", use_container_width=True)

    with col2:
        st.markdown("""
            <div class="center-box">
                <div class="title-box">
                    <div class="title-text">SMART<br>POSTING</div>
                    <br>
                    <p>Social Media Analytics & Smart Insights</p>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if st.button("🚀 ENTER", use_container_width=True):
            st.session_state.page = "auth"
            st.rerun()

    with col3:
        if os.path.exists("assets/graph.png"):
            st.image("assets/graph.png", use_container_width=True)

# ---------------- AUTH PAGE ----------------
def auth_page():
    st.markdown("## 🔐 Smart Posting Access")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    df_users = pd.read_csv(USER_FILE)

    # -------- LOGIN --------
    with tab1:
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = df_users[
                (df_users["Email"] == email) &
                (df_users["Password"] == password)
            ]

            if not user.empty:
                st.success("Login Successful!")
                st.session_state.page = "dashboard"
                st.rerun()
            else:
                st.error("Invalid email or password")

    # -------- SIGN UP --------
    with tab2:
        name = st.text_input("Name")
        dob = st.date_input("Date of Birth")
        email_su = st.text_input("Email", key="su_email")
        password_su = st.text_input("Password", type="password", key="su_pass")

        if st.button("Create Account"):
            if email_su in df_users["Email"].values:
                st.error("Email already exists. Please login.")
            else:
                new_user = pd.DataFrame({
                    "Name": [name],
                    "DOB": [dob],
                    "Email": [email_su],
                    "Password": [password_su]
                })
                new_user.to_csv(USER_FILE, mode="a", header=False, index=False)
                st.success("Account created! Please login.")

# ---------------- DASHBOARD ----------------
def dashboard():
    st.markdown("## 📊 Welcome to Smart Posting Dashboard")
    st.info("Now you can add analytics, Kaggle data & ML predictions here.")

    if st.button("Logout"):
        st.session_state.page = "landing"
        st.rerun()

# ---------------- PAGE ROUTER ----------------
if st.session_state.page == "landing":
    landing_page()
elif st.session_state.page == "auth":
    auth_page()
elif st.session_state.page == "dashboard":
    dashboard()
