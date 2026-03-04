import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

#Page Config
st.set_page_config(page_title="Smart Posting Dashboard", layout="wide")

#Background
st.markdown("""
<style>
.stApp {
    background-color: #2F80ED;
}
</style>
""", unsafe_allow_html=True)

# ML MODEL 
def train_model(data):
    df = data.copy()

    df['post_time'] = pd.to_datetime(df['post_time'], errors='coerce')
    df['post_hour'] = df['post_time'].dt.hour

    df = df.dropna()

    le_platform = LabelEncoder()
    le_type = LabelEncoder()

    df['platform_encoded'] = le_platform.fit_transform(df['platform'])
    df['type_encoded'] = le_type.fit_transform(df['post_type'])

    X = df[['platform_encoded', 'type_encoded', 'post_length', 'post_hour']]
    y = df['engagement_rate']

    model = RandomForestRegressor()
    model.fit(X, y)

    return model, le_platform, le_type

#User File
USER_FILE = "users.json"

def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f)

def authenticate(username, password):
    users = load_users()
    return username in users and str(users[username]) == str(password)

def register_user(username, password):
    users = load_users()
    if username in users:
        return False
    users[username] = str(password)
    save_users(users)
    return True

#Login Page 
def login_page():
    st.title("🔒 Login / Signup")

    tab1, tab2 = st.tabs(["Login", "Signup"])

    with tab1:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if authenticate(username, password):
                st.session_state['logged_in'] = True
                st.session_state['user'] = username
                st.success(f"Welcome {username}")
            else:
                st.error(" Invalid credentials")

    with tab2:
        new_user = st.text_input("New Username")
        new_pass = st.text_input("New Password", type="password")

        if st.button("Signup"):
            if register_user(new_user, new_pass):
                st.success("✅ Registered successfully")
            else:
                st.error("❌ Username exists")

#Dashboard
def dashboard():
    DATA_FILE = "dataset.json"

    try:
        data = pd.read_json(DATA_FILE)
        model, le_platform, le_type = train_model(data)
    except Exception as e:
        st.error(f"Dataset Error: {e}")
        st.stop()

    data['post_time'] = pd.to_datetime(data['post_time'], errors='coerce')
    data['post_hour'] = data['post_time'].dt.hour

    st.title("📊 Smart Posting Dashboard")

    if "step" not in st.session_state:
        st.session_state.step = 1

    #STEP 1
    if st.session_state.step == 1:
        st.subheader("🔍 Predict Your Post Performance")

        user_post_type = st.selectbox("Post Type", data['post_type'].unique())
        user_post_length = st.slider("Post Length", 20, 150, 80)

        if st.button("Next ➡️"):
            st.session_state.step = 2
            st.session_state.user_input = {
                "type": user_post_type,
                "length": user_post_length
            }

    #STEP 2
    elif st.session_state.step == 2:
        user_data = st.session_state.user_input

        filtered_data = data[data['post_type'] == user_data["type"]].copy()

        #GRAPH 1 
        all_platforms = data['platform'].unique()

        engagement_platform = filtered_data.groupby('platform')['engagement_rate'].mean().reset_index()

        all_platforms_df = pd.DataFrame({'platform': all_platforms})

        engagement_platform = all_platforms_df.merge(
            engagement_platform,
            on='platform',
            how='left'
        )

        LOW_VALUE = 1  # change if needed

        engagement_platform['engagement_rate'] = engagement_platform['engagement_rate'].fillna(LOW_VALUE)

        engagement_platform = engagement_platform.sort_values(by='platform')

        peak_platform = engagement_platform.loc[
            engagement_platform['engagement_rate'].idxmax(), 'platform'
        ]

        fig1 = px.line(
            engagement_platform,
            x='platform',
            y='engagement_rate',
            markers=True,
            title="📊 Engagement by Platform (All Platforms)"
        )

        st.plotly_chart(fig1, use_container_width=True)

        #GRAPH 2
        all_hours = pd.DataFrame({'post_hour': list(range(24))})

        posts_by_hour = filtered_data.groupby('post_hour').size().reset_index(name='count')

        posts_by_hour = all_hours.merge(
            posts_by_hour,
            on='post_hour',
            how='left'
        )

        posts_by_hour['count'] = posts_by_hour['count'].fillna(0)

        peak_hour = posts_by_hour.loc[
            posts_by_hour['count'].idxmax(), 'post_hour'
        ]

        fig2 = px.line(
            posts_by_hour,
            x='post_hour',
            y='count',
            markers=True,
            title="⏰ Posts by Time (0–23 Hours)"
        )

        fig2.update_layout(
            xaxis=dict(
                tickmode='linear',
                tick0=0,
                dtick=1
            )
        )

        st.plotly_chart(fig2, use_container_width=True)

        # PREDICTION
        try:
            platform_encoded = le_platform.transform([peak_platform])[0]
            type_encoded = le_type.transform([user_data["type"]])[0]

            input_data = [[platform_encoded, type_encoded, user_data["length"], peak_hour]]
            predicted = model.predict(input_data)[0]

            st.subheader("📈 Prediction Result")
            st.info(f"🔥 Expected Engagement Rate: {int(round(predicted))}")

        except Exception as e:
            st.error(f"Prediction Error: {e}")

        #RECOMMENDATIONS
        st.subheader("📌 Smart Recommendations")
        st.success(f"✅ Best Platform: {peak_platform}")
        st.success(f"⏰ Best Time: {peak_hour}:00")

        if st.button("⬅️ Back"):
            st.session_state.step = 1

#Main
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    dashboard()
else:
    login_page()