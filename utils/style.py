
import streamlit as st


def apply_styles():

    st.html("""
    <style>

    /* =================================
       GLOBAL BACKGROUND
    ================================= */

    .stApp {
        background:
            radial-gradient(
                ellipse at 10% 5%,
                #142747 0%,
                transparent 38%
            ),
            radial-gradient(
                ellipse at 95% 95%,
                #10213e 0%,
                transparent 35%
            ),
            #080e19;

        color: #f1f5fc;
        font-family: 'Inter', sans-serif;
    }

    header {
        background: transparent !important;
    }

    footer {
        visibility: hidden;
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }


    /* =================================
       HEADINGS AND TEXT
    ================================= */

    h1, h2, h3, h4 {
        color: #ffffff !important;
        font-weight: 750 !important;
    }

    p, label, span {
        color: inherit;
    }

    [data-testid="stCaptionContainer"] {
        color: #a7b7cd !important;
    }


    /* =================================
       SIDEBAR
    ================================= */

    [data-testid="stSidebar"] {
        background: #0d1829;
        border-right: 1px solid #263a57;
    }

    [data-testid="stSidebar"] h1 {
        color: #ffffff;
        font-size: 25px;
    }

    [data-testid="stSidebar"] p {
        color: #c1cee0;
    }

    [data-testid="stSidebar"] button {
        border-radius: 9px;
    }

    [data-testid="stSidebar"] a {
        color: #dce8fa !important;
        border-radius: 8px;
    }


    /* =================================
       KPI CARDS
    ================================= */

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            #152944,
            #101e32
        );

        border: 1px solid #29466b;
        border-radius: 14px;
        padding: 20px;

        box-shadow: 0 8px 25px rgba(0,0,0,0.18);
    }

    [data-testid="stMetricLabel"] {
        color: #a9bdd8 !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 800;
    }


    /* =================================
       INPUT FIELDS
    ================================= */

    .stTextInput label,
    .stNumberInput label,
    .stDateInput label,
    .stSelectbox label,
    .stMultiSelect label,
    .stTextArea label {
        color: #e5edf9 !important;
        font-weight: 600;
    }

    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTextArea textarea {
        background: #101d30 !important;
        color: #ffffff !important;
        border: 1px solid #405777 !important;
        border-radius: 9px !important;
    }

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        color: #91a4bd !important;
    }

    [data-baseweb="select"] > div {
        background: #101d30 !important;
        border-color: #405777 !important;
        color: #ffffff !important;
    }

    [data-baseweb="tag"] {
        background: #2466c4 !important;
        color: white !important;
    }


    /* =================================
       BUTTONS
    ================================= */

    .stButton button,
    .stDownloadButton button,
    .stFormSubmitButton button {

        background: linear-gradient(
            100deg,
            #246ff0,
            #438fff
        );

        color: #ffffff !important;
        border: none;
        border-radius: 9px;
        font-weight: 700;

        transition: 0.2s ease;
    }

    .stButton button:hover,
    .stDownloadButton button:hover,
    .stFormSubmitButton button:hover {

        background: linear-gradient(
            100deg,
            #398aff,
            #69aaff
        );

        box-shadow: 0 5px 18px rgba(54,132,255,0.3);
        border: none;
    }


    /* =================================
       DATA TABLES
    ================================= */

    [data-testid="stDataFrame"] {
        border: 1px solid #2b405e;
        border-radius: 12px;
        overflow: hidden;
    }


    /* =================================
       CHART CONTAINERS
    ================================= */

    [data-testid="stVegaLiteChart"],
    [data-testid="stArrowVegaLiteChart"] {
        background: #101d30;
        border: 1px solid #293f5d;
        border-radius: 13px;
        padding: 12px;
    }


    /* =================================
       EXPANDERS
    ================================= */

    [data-testid="stExpander"] {
        background: #101d30;
        border: 1px solid #304764;
        border-radius: 11px;
    }

    [data-testid="stExpander"] summary {
        color: #ffffff !important;
        font-weight: 600;
    }


    /* =================================
       ALERTS AND MESSAGES
    ================================= */

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    hr {
        border-color: #293e5b;
    }


    /* =================================
       MOBILE RESPONSIVENESS
    ================================= */

    @media (max-width: 768px) {

        .block-container {
            padding: 1rem;
        }

        h1 {
            font-size: 26px !important;
        }

        h2 {
            font-size: 21px !important;
        }

        [data-testid="stMetric"] {
            padding: 12px;
        }
    }

    </style>
    """)
