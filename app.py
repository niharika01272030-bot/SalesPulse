
import streamlit as st

from auth import verify_password
from db import get_connection, initialize_database

# Initialize database when the app starts
initialize_database()


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="SalesPulse | Login",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================
# DESIGN AND STYLING
# ==========================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 12% 15%, #172c50 0%, transparent 40%),
        radial-gradient(ellipse at 90% 90%, #14284a 0%, transparent 35%),
        #080e19;
    font-family: 'Inter', sans-serif;
}

header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1250px;
    padding-top: 2.5rem;
    padding-bottom: 2rem;
}

/* LEFT SECTION */

.brand-name {
    color: #ffffff;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand-name span {
    color: #4594ff;
}

.brand-symbol {
    display: inline-flex;
    justify-content: center;
    align-items: center;
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: linear-gradient(135deg, #2474f5, #56b2ff);
    color: white;
    font-size: 22px;
    margin-right: 10px;
}

.tagline {
    display: inline-block;
    margin-top: 75px;
    padding: 9px 15px;
    border: 1px solid #31578c;
    border-radius: 30px;
    background: #132747;
    color: #8dbdff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}

.hero-heading {
    margin-top: 25px;
    color: #ffffff;
    font-size: 48px;
    line-height: 1.18;
    font-weight: 800;
    letter-spacing: -2px;
}

.hero-heading span {
    color: #4b96ff;
}

.hero-text {
    max-width: 450px;
    margin-top: 20px;
    color: #b3c0d3;
    font-size: 15px;
    line-height: 1.8;
}

.feature-row {
    display: flex;
    align-items: center;
    gap: 13px;
    margin-top: 24px;
    color: #e0eafa;
    font-size: 14px;
}

.feature-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: #172e50;
    border: 1px solid #31527f;
    color: #70adff;
    font-size: 18px;
}

.left-footer {
    margin-top: 65px;
    color: #7587a1;
    font-size: 11px;
}

/* RIGHT LOGIN CARD */

.st-key-login_card {
    background: #111c2e;
    border: 1px solid #293c57;
    border-radius: 20px;
    padding: 30px 30px 22px 30px;
    box-shadow: 0 25px 70px rgba(0,0,0,0.4);
    max-width: 470px;
    margin: 25px auto 0 auto;
}

/* LOGIN TEXT */

.login-heading {
    color: #ffffff;
    text-align: center;
    font-size: 28px;
    font-weight: 800;
}

.login-description {
    color: #aab9cd;
    text-align: center;
    font-size: 13px;
    margin-top: 7px;
    margin-bottom: 24px;
}

/* INPUTS */

.stTextInput label {
    color: #e9f0fa !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}

.stTextInput input {
    background: #0a1424 !important;
    color: #ffffff !important;
    border: 1px solid #40536e !important;
    border-radius: 9px !important;
    height: 45px !important;
}

.stTextInput input::placeholder {
    color: #8495ad !important;
}

.stTextInput input:focus {
    border-color: #438eff !important;
    box-shadow: 0 0 0 2px rgba(67,142,255,0.18) !important;
}

/* SIGN IN BUTTON */

.stFormSubmitButton button {
    width: 100%;
    height: 46px;
    margin-top: 12px;
    background: linear-gradient(90deg, #2674f5, #438fff);
    color: #ffffff !important;
    border: none;
    border-radius: 9px;
    font-size: 14px;
    font-weight: 700;
}

.stFormSubmitButton button:hover {
    background: linear-gradient(90deg, #398aff, #62a8ff);
    box-shadow: 0 5px 20px rgba(57,132,255,0.3);
}

/* SOCIAL BUTTONS */

.st-key-google_button button,
.st-key-github_button button {
    width: 100%;
    height: 43px;
    background: #182840;
    color: #f4f7ff !important;
    border: 1px solid #40536e;
    border-radius: 9px;
    font-weight: 600;
    font-size: 12px;
}

.st-key-google_button button:hover,
.st-key-github_button button:hover {
    background: #243b5b;
    border-color: #5c8bc6;
}

/* FORGOT PASSWORD */

.st-key-forgot_button button {
    background: transparent;
    border: none;
    color: #69a8ff !important;
    font-size: 12px;
    padding: 0;
}

.st-key-forgot_button button:hover {
    color: #a1caff !important;
}

/* DIVIDER AND FOOTER */

.divider {
    display: flex;
    align-items: center;
    gap: 12px;
    color: #8798b0;
    font-size: 10px;
    margin: 20px 0;
}

.divider:before,
.divider:after {
    content: "";
    height: 1px;
    background: #34465e;
    flex: 1;
}

.security-note {
    color: #8294ad;
    font-size: 11px;
    text-align: center;
    line-height: 1.7;
    margin-top: 18px;
}

.stAlert {
    border-radius: 10px;
}

@media (max-width: 768px) {
    .hero-heading {
        font-size: 35px;
    }

    .tagline {
        margin-top: 35px;
    }

    .left-footer {
        margin-top: 30px;
    }

    .st-key-login_card {
        padding: 22px 18px;
    }
}

</style>
""")


# ==========================================
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False


# ==========================================
# LOGIN AUTHENTICATION
# ==========================================

def login_user(email, password):

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id, name, email, password_hash, role
            FROM users
            WHERE email = ? AND is_active = 1
            """,
            (email.strip().lower(),)
        ).fetchone()

        if user and verify_password(
            password,
            user["password_hash"]
        ):

            st.session_state["logged_in"] = True
            st.session_state["user_id"] = user["id"]
            st.session_state["user_name"] = user["name"]
            st.session_state["user_email"] = user["email"]
            st.session_state["user_role"] = user["role"]

            return True

        return False

    finally:
        connection.close()


# ==========================================
# DASHBOARD AFTER LOGIN
# ==========================================

if st.session_state["logged_in"]:
    st.switch_page("pages/1_Dashboard.py")


# ==========================================
# LOGIN PAGE
# ==========================================

else:

    left, right = st.columns(
        [1.05, 0.95],
        gap="large"
    )

    # LEFT SIDE - BRANDING

    with left:

        st.html("""
        <div style="padding:35px 20px 20px 15px;">

            <div class="brand-name">
                <span class="brand-symbol">▥</span>
                Sales<span>Pulse</span>
            </div>

            <div class="tagline">
                SALES INTELLIGENCE PLATFORM
            </div>

            <div class="hero-heading">
                Turn your data<br>
                into <span>better decisions.</span>
            </div>

            <div class="hero-text">
                A smarter way to manage sales, understand
                business performance, and discover insights
                that help your business grow.
            </div>

            <div class="feature-row">
                <div class="feature-icon">↗</div>
                Real-time sales performance tracking
            </div>

            <div class="feature-row">
                <div class="feature-icon">▤</div>
                Interactive reports and analytics
            </div>

            <div class="feature-row">
                <div class="feature-icon">◈</div>
                Secure access to business data
            </div>

            <div class="left-footer">
                © 2026 SalesPulse Analytics. All rights reserved.
            </div>

        </div>
        """)

    # RIGHT SIDE - LOGIN CARD

    with right:

        with st.container(key="login_card"):

            st.html("""
            <div class="login-heading">
                Welcome back
            </div>

            <div class="login-description">
                Sign in to access your analytics workspace
            </div>
            """)

            # GOOGLE AND GITHUB BUTTONS

            google, github = st.columns(2, gap="small")

            with google:
                if st.button(
                    "🌐 Google",
                    key="google_button",
                    use_container_width=True
                ):
                    st.info(
                        "Google sign-in will be activated "
                        "after project development."
                    )

            with github:
                if st.button(
                    "● GitHub",
                    key="github_button",
                    use_container_width=True
                ):
                    st.info(
                        "GitHub sign-in will be activated "
                        "after project development."
                    )

            st.html("""
            <div class="divider">
                OR CONTINUE WITH EMAIL
            </div>
            """)

            # EMAIL LOGIN FORM

            with st.form("login_form"):

                email = st.text_input(
                    "Email address",
                    placeholder="Enter your email"
                )

                password = st.text_input(
                    "Password",
                    placeholder="Enter your password",
                    type="password"
                )

                submit = st.form_submit_button(
                    "Sign in  →",
                    use_container_width=True
                )

                if submit:

                    if not email.strip() or not password:
                        st.error(
                            "Please enter your email and password."
                        )

                    elif login_user(email, password):
                        st.rerun()

                    else:
                        st.error(
                            "Invalid email or password."
                        )

            # FORGOT PASSWORD

            forgot_col, empty_col = st.columns([1, 1])

            with forgot_col:

                if st.button(
                    "Forgot password?",
                    key="forgot_button"
                ):
                    st.info(
                        "Password recovery will be activated "
                        "after project development."
                    )

            st.html("""
            <div class="security-note">
                🔒 Your account is protected with secure
                password hashing.<br>
                Only authorised users can access this workspace.
            </div>
            """)
