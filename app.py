import streamlit as st
import pandas as pd
import os
from google import genai
from google.genai import types
import time

# ==================== Page Config ====================
st.set_page_config(
    layout="wide",
    page_title="CSV Analyzer Pro ✨",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# ==================== Session State for Theme ====================
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

def toggle_theme():
    st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'

# ==================== Advanced CSS Styling ====================
def get_theme_css():
    if st.session_state.theme == 'dark':
        return """
            /* Dark Theme Variables */
            :root {
                --bg-primary: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
                --bg-secondary: rgba(255, 255, 255, 0.03);
                --bg-card: rgba(255, 255, 255, 0.06);
                --text-primary: #ffffff;
                --text-secondary: #b8c1ec;
                --accent-primary: #6c63ff;
                --accent-secondary: #ff6b6b;
                --accent-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                --shadow-color: rgba(0, 0, 0, 0.55);
                --border-color: rgba(255, 255, 255, 0.06);
                --highlight: #ffd93d;
            }
        """
    else:
        return """
            /* Light Theme Variables */
            :root {
                --bg-primary: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                --bg-secondary: rgba(0, 0, 0, 0.03);
                --bg-card: rgba(255, 255, 255, 0.95);
                --text-primary: #2d3748;
                --text-secondary: #4a5568;
                --accent-primary: #5a67d8;
                --accent-secondary: #ed64a6;
                --accent-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                --shadow-color: rgba(0, 0, 0, 0.12);
                --border-color: rgba(0, 0, 0, 0.08);
                --highlight: #f6ad55;
            }
        """

st.markdown(f"""
    <style>
        {get_theme_css()}
        
        /* Import Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap');
        
        /* Global Styles */
        .stApp {{
            background: var(--bg-primary);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            transition: background 0.3s ease;
            padding-top: 1.5rem;
        }}
        
        /* Animated Title */
        .main-title {{
            font-size: 3.0rem;
            font-weight: 800;
            text-align: center;
            background: var(--accent-gradient);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            text-shadow: 0 0 30px rgba(108, 99, 255, 0.18);
            animation: titleGlow 3s ease-in-out infinite alternate, slideDown 0.9s ease-out;
            margin-bottom: 0.5rem;
            letter-spacing: -0.02em;
        }}
        
        @keyframes titleGlow {{
            from {{ filter: brightness(1); }}
            to {{ filter: brightness(1.18); }}
        }}
        
        @keyframes slideDown {{
            from {{ opacity: 0; transform: translateY(-20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        /* Glassmorphism Cards */
        [data-testid="stMetric"] {{
            background: var(--bg-card);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 1rem;
            box-shadow: 0 8px 24px var(--shadow-color);
            transition: all 0.28s cubic-bezier(0.4, 0, 0.2, 1);
            animation: fadeInUp 0.6s ease-out;
            position: relative;
            overflow: hidden;
        }}
        
        [data-testid="stMetric"]::before {{
            content: "";
            position: absolute;
            top: 0;
            left: -50%;
            width: 200%;
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.12), transparent);
            animation: shimmer 4s infinite linear;
        }}
        
        @keyframes shimmer {{
            0% {{ transform: translateX(-50%); }}
            100% {{ transform: translateX(50%); }}
        }}
        
        [data-testid="stMetric"]:hover {{
            transform: translateY(-6px) scale(1.02);
            box-shadow: 0 18px 48px var(--shadow-color);
            border-color: var(--accent-primary);
        }}
        
        [data-testid="stMetricValue"] {{
            font-size: 1.6rem;
            font-weight: 700;
            color: var(--text-primary);
            font-family: 'JetBrains Mono', monospace;
        }}
        
        [data-testid="stMetricLabel"] {{
            font-size: 0.9rem;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        
        /* Modern Buttons */
        .stButton > button {{
            background: var(--accent-gradient);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.65rem 1.6rem;
            font-weight: 700;
            font-size: 0.98rem;
            letter-spacing: 0.02em;
            box-shadow: 0 6px 20px rgba(108, 99, 255, 0.22);
            transition: all 0.28s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }}
        
        .stButton > button::before {{
            content: "";
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.12), transparent);
            transition: left 0.5s;
        }}
        
        .stButton > button:hover {{
            transform: translateY(-3px) scale(1.02);
            box-shadow: 0 10px 30px rgba(108, 99, 255, 0.28);
        }}
        
        .stButton > button:hover::before {{
            left: 100%;
        }}
        
        .stButton > button:active {{
            transform: translateY(0) scale(0.99);
        }}
        
        /* Theme Toggle Button (fixed) */
        .theme-toggle {{
            position: fixed;
            top: 1rem;
            right: 1rem;
            z-index: 1000;
            background: var(--accent-gradient);
            border: none;
            border-radius: 50%;
            width: 46px;
            height: 46px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 6px 22px var(--shadow-color);
            transition: transform 0.35s ease, box-shadow 0.35s ease;
        }}
        
        .theme-toggle:hover {{
            transform: rotate(180deg) scale(1.06);
        }}
        
        /* Sidebar Styling */
        section[data-testid="stSidebar"] {{
            background: var(--bg-secondary);
            backdrop-filter: blur(8px);
            border-right: 1px solid var(--border-color);
            padding-top: 1rem;
        }}
        
        section[data-testid="stSidebar"] .stMarkdown {{
            color: var(--text-primary);
        }}
        
        section[data-testid="stSidebar"] h1, 
        section[data-testid="stSidebar"] h2, 
        section[data-testid="stSidebar"] h3 {{
            color: var(--text-primary);
            font-weight: 700;
            margin-top: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        
        /* Divider Styling */
        section[data-testid="stSidebar"] hr {{
            border: none;
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.06), transparent);
            margin: 1rem 0;
            opacity: 0.6;
        }}
        
        /* Info/Warning/Error Boxes */
        .stAlert {{
            background: var(--bg-card);
            backdrop-filter: blur(6px);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            animation: slideInLeft 0.5s ease-out;
        }}
        
        @keyframes slideInLeft {{
            from {{ opacity: 0; transform: translateX(-20px); }}
            to {{ opacity: 1; transform: translateX(0); }}
        }}
        
        /* Dataframe Styling */
        .dataframe, div[data-testid="stDataFrame"] > div {{
            border-radius: 14px !important;
            overflow: hidden;
            box-shadow: 0 12px 30px var(--shadow-color);
            background: var(--bg-card) !important;
            backdrop-filter: blur(8px);
            border: 1px solid var(--border-color);
            transition: all 0.28s ease;
            animation: fadeInUp 0.7s ease-out;
        }}
        
        div[data-testid="stDataFrame"]:hover > div {{
            transform: scale(1.01);
            box-shadow: 0 18px 40px var(--shadow-color);
        }}
        
        /* Expander Styling */
        .streamlit-expanderHeader {{
            background: var(--bg-card);
            border-radius: 12px;
            font-weight: 600;
            color: var(--text-primary) !important;
            transition: all 0.25s ease;
        }}
        
        .streamlit-expanderHeader:hover {{
            background: var(--accent-gradient);
            transform: translateX(4px);
        }}
        
        /* Text Input & Text Area */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            color: var(--text-primary);
            font-family: 'Inter', sans-serif;
            transition: all 0.25s ease;
            padding: 0.6rem;
        }}
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {{
            border-color: var(--accent-primary);
            box-shadow: 0 0 0 3px rgba(108, 99, 255, 0.08);
            outline: none;
        }}
        
        /* Select Box */
        .stSelectbox > div > div {{
            background: var(--bg-card);
            border-radius: 12px;
            border: 1px solid var(--border-color);
        }}
        
        /* Radio Buttons */
        .stRadio > div {{
            background: var(--bg-card);
            padding: 0.8rem;
            border-radius: 12px;
            border: 1px solid var(--border-color);
        }}
        
        /* Success/Error Messages */
        .stSuccess, .stError {{
            border-radius: 12px;
            padding: 0.9rem;
            font-weight: 600;
            animation: slideInRight 0.45s ease-out;
        }}
        
        @keyframes slideInRight {{
            from {{ opacity: 0; transform: translateX(20px); }}
            to {{ opacity: 1; transform: translateX(0); }}
        }}
        
        /* Footer */
        .footer {{
            text-align: center;
            padding: 2rem 0 1.5rem;
            color: var(--text-secondary);
            font-size: 0.9rem;
            margin-top: 3rem;
            border-top: 1px solid var(--border-color);
            animation: fadeIn 0.9s ease-out;
        }}
        
        /* Animations */
        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(12px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}
        
        /* Spinner */
        .stSpinner > div {{
            border-color: var(--accent-primary) !important;
        }}
        
        /* Subheader */
        .stMarkdown h2 {{
            color: var(--text-primary);
            font-weight: 700;
            margin: 1.6rem 0 0.6rem;
            padding-bottom: 0.3rem;
            border-bottom: 2px solid rgba(255,255,255,0.02);
            -webkit-background-clip: text;
        }}
        
        /* Download Button */
        .stDownloadButton > button {{
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
            font-weight: 700;
            border-radius: 12px;
            transition: all 0.25s ease;
        }}
        
        .stDownloadButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 28px rgba(56, 239, 125, 0.15);
        }}
        
        /* Custom scrollbar */
        ::-webkit-scrollbar {{
            width: 10px;
            height: 10px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: var(--bg-secondary);
            border-radius: 10px;
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: linear-gradient(90deg, rgba(102,126,234,0.8), rgba(118,75,162,0.8));
            border-radius: 10px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: var(--accent-primary);
        }}
    </style>
""", unsafe_allow_html=True)

# ==================== Core Functions ====================
@st.cache_data
def load_csv(file):
    """Cache CSV loading for better performance"""
    try:
        return pd.read_csv(file)
    except Exception:
        # try fallback with explicit encoding
        return pd.read_csv(file, encoding='utf-8', engine='python')

def chat_with_csv(df, query):
    """Analyze CSV data using Gemini AI"""
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    csv_data = df.to_csv(index=False)
    analysis_prompt = f"""
    You are an expert data analyst. Analyze this CSV dataset and provide insights.

    Dataset:
    {csv_data}

    User Query: {query}

    Please provide:
    1. Direct answer to the query
    2. Key insights and patterns
    3. Statistical summary if relevant
    4. Recommendations or next steps
    5. Potential visualization suggestions

    Format your response with clear sections and bullet points where appropriate.
    """
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=analysis_prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=2048,
            )
        )
        return response.text
    except Exception as e:
        return f"⚠️ Error analyzing data: {str(e)}"

def chat_with_csv_file_upload(csv_file, query):
    """Direct file analysis using Gemini AI"""
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    try:
        csv_bytes = csv_file.getvalue()
        analysis_prompt = f"""
        You are an expert data analyst. Analyze this CSV dataset comprehensively.
        
        User Query: {query}
        
        Provide:
        - Summary statistics and data overview
        - Key insights and patterns
        - Trends and anomalies
        - Actionable recommendations
        - Suggested visualizations
        
        Be specific and use numbers where relevant.
        """
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=csv_bytes, mime_type="text/csv"),
                analysis_prompt
            ],
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=2048,
            )
        )
        return response.text
    except Exception as e:
        return f"⚠️ Error analyzing CSV file: {str(e)}"

# ==================== Theme Toggle ====================
col_title, col_theme = st.columns([10, 1])
with col_theme:
    theme_icon = "🌙" if st.session_state.theme == 'dark' else "☀️"
    # render a small clickable icon (button) to toggle theme
    if st.button(theme_icon, key="theme_toggle", help="Toggle theme"):
        toggle_theme()
        # Re-render app to apply CSS theme
        st.experimental_rerun()

# ==================== Main Header ====================
st.markdown("<h1 class='main-title'>📊 CSV Analyzer Pro</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: var(--text-secondary); font-size: 1.05rem; margin-bottom: 1.25rem;'>Transform your data into insights with AI-powered analysis — polished UI / UX with theme toggle, animations and glassmorphism</p>", unsafe_allow_html=True)

# ==================== Sidebar ====================
with st.sidebar:
    st.markdown("### ⚙️ Configuration Panel")
    st.markdown("---")
    
    # API Key Section
    st.markdown("#### 🔑 API Configuration")
    api_key_status = "✅ Connected" if os.getenv("GEMINI_API_KEY") else "🔴 Not Connected"
    st.markdown(f"**Status:** {api_key_status}")
    
    if not os.getenv("GEMINI_API_KEY"):
        gemini_key = st.text_input("Enter Gemini API Key:", type="password", placeholder="Your API key...")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key
            st.success("🎉 API Key configured!")
            time.sleep(0.6)
            st.experimental_rerun()
    
    st.markdown("---")
    
    # File Upload Section
    st.markdown("#### 📁 Data Import")
    st.info("💡 Upload one or more CSV files for intelligent analysis")
    input_csvs = st.file_uploader(
        "Choose CSV files", 
        type=['csv'], 
        accept_multiple_files=True,
        help="Support for multiple CSV files"
    )
    
    st.markdown("---")
    
    # Quick Tips
    st.markdown("#### 💡 Quick Tips")
    st.markdown("""
    - 📈 Ask for trends and patterns
    - 🔍 Request specific insights
    - 📊 Get visualization suggestions
    - 🤖 Let AI find hidden correlations
    """)

# ==================== Main Content ====================
if input_csvs:
    # File Selection
    selected_file = st.selectbox(
        "📂 Select active dataset:", 
        [file.name for file in input_csvs],
        help="Choose which CSV to analyze"
    )
    selected_index = [file.name for file in input_csvs].index(selected_file)
    
    try:
        # Load Data with progress
        with st.spinner(f"Loading {selected_file}..."):
            data = load_csv(input_csvs[selected_index])
        
        st.success(f"✅ **{selected_file}** loaded successfully!")
        
        # Metrics Dashboard
        st.markdown("### 📊 Dataset Overview")
        col1, col2, col3, col4 = st.columns(4, gap="large")
        
        with col1:
            st.metric(
                label="📏 Total Rows", 
                value=f"{len(data):,}",
                delta="Dataset size"
            )
        
        with col2:
            st.metric(
                label="📐 Columns", 
                value=len(data.columns),
                delta="Features"
            )
        
        with col3:
            null_count = int(data.isnull().sum().sum())
            pct = (null_count/(len(data)*len(data.columns))*100) if (len(data)*len(data.columns)) > 0 else 0
            st.metric(
                label="❓ Missing Values", 
                value=f"{null_count:,}",
                delta=f"{pct:.1f}%" if null_count > 0 else "Complete"
            )
        
        with col4:
            memory_kb = data.memory_usage().sum() / 1024
            if memory_kb < 1024:
                memory_val = f"{memory_kb:.1f} KB"
            else:
                memory_val = f"{memory_kb/1024:.1f} MB"
            st.metric(
                label="💾 Memory", 
                value=memory_val,
                delta="Usage"
            )
        
        # Data Preview
        st.markdown("### 🔎 Data Preview")
        
        tab1, tab2, tab3 = st.tabs(["📋 First 10 Rows", "📊 Column Information", "📈 Basic Statistics"])
        
        with tab1:
            st.dataframe(
                data.head(10), 
                use_container_width=True,
                height=360
            )
        
        with tab2:
            col_info = pd.DataFrame({
                'Column': data.columns,
                'Type': data.dtypes.astype(str),
                'Non-Null': data.count().values,
                'Null': data.isnull().sum().values,
                'Unique': data.nunique().values
            })
            st.dataframe(col_info, use_container_width=True, height=360)
        
        with tab3:
            numeric_cols = data.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                st.dataframe(
                    data[numeric_cols].describe().round(2), 
                    use_container_width=True,
                    height=360
                )
            else:
                st.info("No numerical columns found for statistical summary")
        
        # AI Chat Interface
        st.markdown("### 🤖 AI-Powered Analysis")
        
        # Example queries with emojis
        example_queries = [
            "📊 Summarize key insights from this dataset",
            "🔍 Find correlations between variables",
            "📈 Identify trends and patterns",
            "⚠️ Detect anomalies or outliers",
            "💡 Suggest data visualizations",
            "🎯 Provide actionable recommendations"
        ]
        
        selected_example = st.selectbox(
            "✨ Quick prompts:", 
            ["Custom query..."] + example_queries,
            help="Select a pre-defined query or write your own"
        )
        
        query_text = "" if selected_example == "Custom query..." else selected_example
        
        input_text = st.text_area(
            "💬 Ask anything about your data:", 
            value=query_text,
            height=120,
            placeholder="E.g., What are the top 5 insights from this data?"
        )
        
        col1, col2 = st.columns([2, 1], gap="medium")
        with col1:
            analysis_method = st.radio(
                "🔧 Analysis method:", 
                ["⚡ Fast Analysis", "🔬 Deep Analysis"],
                help="Fast: Quick DataFrame analysis | Deep: Comprehensive file analysis"
            )
        
        with col2:
            # Use a standard button (avoid unsupported params)
            analyze_button = st.button("🚀 Analyze with AI", key="analyze_button")
        
        if analyze_button:
            if not input_text or input_text.strip() == "":
                st.warning("✍️ Please enter a query for the AI to analyze.")
            elif not os.getenv("GEMINI_API_KEY"):
                st.error("❌ Please configure your Gemini API key in the sidebar!")
            else:
                with st.spinner("🧠 AI is analyzing your data... This may take a moment..."):
                    if analysis_method == "⚡ Fast Analysis":
                        result = chat_with_csv(data, input_text)
                    else:
                        result = chat_with_csv_file_upload(input_csvs[selected_index], input_text)
                
                st.markdown("### 🎯 Analysis Results")
                
                # Results container with custom styling
                result_container = st.container()
                with result_container:
                    # Display as markdown (clauses may contain markdown elements)
                    st.markdown(result)
                
                # Download results
                filename = f"analysis_{selected_file.replace('.csv','')}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.md"
                st.download_button(
                    label="💾 Download Analysis Report",
                    data=f"# CSV Analysis Report\n\n**File:** {selected_file}\n**Query:** {input_text}\n\n---\n\n{result}",
                    file_name=filename,
                    mime="text/markdown"
                )
        
    except Exception as e:
        st.error(f"⚠️ Error reading CSV: {str(e)}")
        st.info("Please ensure your CSV file is properly formatted and try again.")
        
else:
    # Welcome Screen
    st.markdown("""
        <div style='text-align: center; padding: 2rem; background: var(--bg-card); border-radius: 16px; margin: 1.5rem 0;'>
            <h2 style='color: var(--text-primary); margin-bottom: 0.5rem;'>👋 Welcome to CSV Analyzer Pro</h2>
            <p style='color: var(--text-secondary); font-size: 1rem; margin-bottom: 1rem;'>
                Upload your CSV files to unlock powerful AI-driven insights
            </p>
            <div style='display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap; margin-top: 1rem;'>
                <div style='text-align: center;'>
                    <div style='font-size: 2rem; margin-bottom: 0.25rem;'>📁</div>
                    <p style='color: var(--text-secondary); margin: 0;'>Upload Data</p>
                </div>
                <div style='text-align: center;'>
                    <div style='font-size: 2rem; margin-bottom: 0.25rem;'>🤖</div>
                    <p style='color: var(--text-secondary); margin: 0;'>AI Analysis</p>
                </div>
                <div style='text-align: center;'>
                    <div style='font-size: 2rem; margin-bottom: 0.25rem;'>📊</div>
                    <p style='color: var(--text-secondary); margin: 0;'>Get Insights</p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Features Grid
    st.markdown("### ✨ Features")
    col1, col2, col3 = st.columns(3, gap="large")
    
    with col1:
        st.markdown("""
            <div style='background: var(--bg-card); padding: 1rem; border-radius: 12px; height: 130px;'>
                <h4 style='color: var(--accent-primary); margin-bottom: 0.4rem;'>🚀 Fast Processing</h4>
                <p style='color: var(--text-secondary); margin: 0;'>Analyze large datasets quickly with caching and efficient parsing.</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div style='background: var(--bg-card); padding: 1rem; border-radius: 12px; height: 130px;'>
                <h4 style='color: var(--accent-primary); margin-bottom: 0.4rem;'>🧠 AI-Powered</h4>
                <p style='color: var(--text-secondary); margin: 0;'>Leverage Gemini 2.5 for intelligent, context-aware analysis.</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div style='background: var(--bg-card); padding: 1rem; border-radius: 12px; height: 130px;'>
                <h4 style='color: var(--accent-primary); margin-bottom: 0.4rem;'>📈 Smart Insights</h4>
                <p style='color: var(--text-secondary); margin: 0;'>Discover trends, anomalies, and suggested visualizations automatically.</p>
            </div>
        """, unsafe_allow_html=True)

# ==================== Footer ====================
st.markdown("""
    <div class='footer'>
        <p>⚡ Powered by Gemini 2.5 Flash-Lite | 🚀 Built with Streamlit | 🎨 Made with ❤️ by Shrish</p>
        <p style='margin-top: 0.4rem; opacity: 0.85;'>Version 2.0 - Professional Dashboard Edition</p>
    </div>
""", unsafe_allow_html=True)
