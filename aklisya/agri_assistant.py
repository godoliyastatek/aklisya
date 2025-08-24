import streamlit as st
import pandas as pd
import os
import datetime

st.set_page_config(page_title="🌱 AI Agricultural Assistant", layout="wide")

USER_FILE = "users.csv"

# ---------- USER DATA HANDLING ----------
if not os.path.exists(USER_FILE):
    pd.DataFrame(columns=["full_name","email","phone","organization","username","password"]).to_csv(USER_FILE, index=False)

def load_users():
    return pd.read_csv(USER_FILE)

def save_users(df):
    df.to_csv(USER_FILE, index=False)

def add_user(full_name, email, phone, organization, username, password):
    df = load_users()
    if username in df["username"].values:
        return False  # username exists
    new_user = pd.DataFrame([[full_name,email,phone,organization,username,password]], columns=df.columns)
    df = pd.concat([df, new_user], ignore_index=True)
    save_users(df)
    return True

def check_login(username, password):
    df = load_users()
    match = df[(df["username"] == username) & (df["password"] == password)]
    return not match.empty


# ---------- DASHBOARD PAGES ----------
def crop_recommendation():
    st.subheader("🌾 Crop Recommendation")
    soil_type = st.selectbox("Select Soil Type", ["Loamy", "Sandy", "Clay", "Silty"])
    rainfall = st.slider("Average Rainfall (mm)", 50, 300, 120)
    st.write(f"✅ Based on soil: **{soil_type}** and rainfall: **{rainfall}mm**, recommended crop is **Maize 🌽**")

def soil_analysis():
    st.subheader("🧪 Soil Analysis")
    img = st.file_uploader("Upload Soil/Leaf Image", type=["jpg", "png", "jpeg"])
    if img:
        st.image(img, caption="Uploaded sample", width=300)
        st.info("🧪 (Placeholder) Analysis: Healthy soil with good nitrogen content.")

def weather_advice():
    st.subheader("☁️ Weather & Irrigation Advice")
    temp = st.slider("Temperature (°C)", 10, 40, 25)
    humidity = st.slider("Humidity (%)", 20, 100, 70)
    if temp > 30 and humidity < 40:
        st.warning("💧 High evaporation risk. Irrigate crops today.")
    else:
        st.success("🌦️ No irrigation needed today.")

def farmer_notebook():
    st.subheader("📓 Farmer Notebook")
    note = st.text_area("Write your note:")
    if st.button("Save Note"):
        with open("farmer_notes.txt", "a") as f:
            f.write(f"{datetime.datetime.now()} - {st.session_state['username']}: {note}\n")
        st.success("✅ Note saved!")

def profile_page():
    st.subheader("👤 Your Profile")

    users = load_users()
    user_row = users[users["username"] == st.session_state["username"]].iloc[0]

    full_name = st.text_input("Full Name", user_row["full_name"])
    email = st.text_input("Email", user_row["email"])
    phone = st.text_input("Phone Number", user_row["phone"])
    org = st.text_input("Organization", user_row["organization"])
    password = st.text_input("Password", type="password", value=user_row["password"])

    if st.button("💾 Update Profile"):
        users.loc[users["username"] == st.session_state["username"],
                  ["full_name","email","phone","organization","password"]] = [
                      full_name,email,phone,org,password
                  ]
        save_users(users)
        st.success("✅ Profile updated successfully!")


# ---------- MAIN DASHBOARD ----------
def dashboard():
    st.title("🌱 AI Agricultural Assistant")
    st.success(f"Welcome {st.session_state['username']}!")

    # Sidebar navigation
    option = st.sidebar.radio("📌 Navigation", [
        "🌾 Crop Recommendation",
        "🧪 Soil Analysis",
        "☁️ Weather & Irrigation Advice",
        "📓 Farmer Notebook",
        "👤 Profile"
    ])

    if st.sidebar.button("🚪 Logout"):
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.rerun()

    if option == "🌾 Crop Recommendation":
        crop_recommendation()
    elif option == "🧪 Soil Analysis":
        soil_analysis()
    elif option == "☁️ Weather & Irrigation Advice":
        weather_advice()
    elif option == "📓 Farmer Notebook":
        farmer_notebook()
    elif option == "👤 Profile":
        profile_page()


# ---------- LOGIN & REGISTER ----------
def login_register():
    st.title("🌱 AI Agricultural Assistant")

    choice = st.radio("Choose an option:", ["🔑 Login", "📝 Register"])

    if choice == "🔑 Login":
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if check_login(username, password):
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                st.rerun()
            else:
                st.error("❌ Invalid username or password")

    else:
        full_name = st.text_input("Full Name")
        email = st.text_input("Email")
        phone = st.text_input("Phone")
        org = st.text_input("Organization (optional)")
        username = st.text_input("Choose Username")
        password = st.text_input("Choose Password", type="password")

        if st.button("Register"):
            if add_user(full_name, email, phone, org, username, password):
                st.success("✅ Registered successfully! You can login now.")
            else:
                st.error("⚠️ Username already exists.")


# ---------- MAIN ----------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""

if st.session_state["logged_in"]:
    dashboard()
else:
    login_register()
