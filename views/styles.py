"""VIEW HELPER: Responsive CSS and subtle animations for Streamlit."""
import streamlit as st


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        /* Import clean modern font */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Smooth fade-in animation for page sections */
        @keyframes fadeUp {
            from {
                opacity: 0;
                transform: translateY(14px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .main .block-container {
            max-width: 1120px;
            padding-top: 2rem;
            padding-bottom: 3rem;
            animation: fadeUp 0.55s ease-out;
        }

        /* Hero Banner */
        .hero-card {
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #2563eb 100%);
            color: #f8fafc;
            padding: 1.75rem 2rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 12px 28px rgba(15, 23, 42, 0.18);
            animation: fadeUp 0.6s ease-out;
        }
        .hero-card h1 {
            margin: 0 0 0.4rem 0;
            font-size: clamp(1.5rem, 2.8vw, 2.1rem);
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #ffffff;
        }
        .hero-card p {
            margin: 0;
            font-size: 0.98rem;
            color: #dbeafe;
            max-width: 72ch;
        }
        .hero-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.25);
            color: #e0f2fe;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            margin-bottom: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        /* Styled interactive cards */
        .info-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 1.25rem 1.4rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
            animation: fadeUp 0.5s ease-out;
        }
        .info-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 24px rgba(37, 99, 235, 0.10);
            border-color: #93c5fd;
        }

        /* Primary Submit Button Polish */
        div.stButton > button[kind="primary"],
        div.stFormSubmitButton > button {
            background: linear-gradient(90deg, #2563eb, #1d4ed8);
            color: #ffffff;
            border: none;
            border-radius: 10px;
            padding: 0.6rem 1.4rem;
            font-weight: 600;
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }
        div.stButton > button[kind="primary"]:hover,
        div.stFormSubmitButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 18px rgba(37, 99, 235, 0.28);
        }

        /* Mobile responsiveness */
        @media (max-width: 768px) {
            .main .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
                padding-top: 1.2rem;
            }
            .hero-card {
                padding: 1.25rem 1.2rem;
                border-radius: 12px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
