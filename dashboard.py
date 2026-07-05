# dashboard.py
import streamlit as st
import json
import pandas as pd
from pathlib import Path
from PIL import Image
import subprocess
import sys
import os
import time

# Page configuration
st.set_page_config(
    page_title="Prahari · Genomic Surveillance",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Merged CSS: Elegant gradient header + GitHub-inspired elements
st.markdown("""
<style>
    /* Import GitHub font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* Main container */
    .main {
        padding: 0rem 1rem;
        background-color: #ffffff;
    }
    
    .main > div {
        background-color: #ffffff;
    }
    
    /* Header - Elegant gradient from Code 1 */
    .header-container {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem 2rem 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        border: 1px solid #e0e0e0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .header-title {
        color: #ffffff;
        font-size: 2.5rem;
        font-weight: 300;
        letter-spacing: 2px;
        margin: 0;
        padding: 0;
    }
    
    .header-title span {
        color: #6ec6e8;
        font-weight: 400;
    }
    
    .header-subtitle {
        color: #a8d8ea;
        font-size: 1rem;
        font-weight: 300;
        margin-top: 0.5rem;
        opacity: 0.8;
    }
    
    .header-subtitle strong {
        color: #ffffff;
        font-weight: 400;
    }
    
    /* Header badges */
    .header-badge {
        display: inline-block;
        padding: 0.2rem 0.8rem;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 500;
        background: rgba(255, 255, 255, 0.12);
        color: #a8d8ea;
        border: 1px solid rgba(255, 255, 255, 0.1);
        letter-spacing: 0.5px;
    }
    
    /* Metric cards - GitHub style from Code 2 */
    .metric-container {
        background: #f6f8fa;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        border: 1px solid #d0d7de;
        transition: all 0.2s ease;
    }
    
    .metric-container:hover {
        background: #f0f2f4;
    }
    
    .metric-label {
        color: #57606a;
        font-size: 0.7rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .metric-value {
        color: #24292f;
        font-size: 1.5rem;
        font-weight: 600;
        margin-top: 0.1rem;
        letter-spacing: -0.5px;
    }
    
    /* Section containers - GitHub style */
    .section-container {
        background: #ffffff;
        padding: 1.25rem;
        border-radius: 6px;
        border: 1px solid #d0d7de;
        margin-bottom: 1rem;
    }
    
    .section-title {
        color: #24292f;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid #d0d7de;
    }
    
    /* Terminal container - GitHub style */
    .terminal-wrapper {
        margin: 0.5rem 0 1.5rem 0;
    }
    
    .terminal-container {
        background: #0d1117;
        border-radius: 6px;
        border: 1px solid #30363d;
        overflow: hidden;
    }
    
    .terminal-header {
        background: #161b22;
        padding: 0.5rem 1rem;
        border-bottom: 1px solid #30363d;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .terminal-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        display: inline-block;
        flex-shrink: 0;
    }
    
    .terminal-dot.red { background: #ff5f56; }
    .terminal-dot.yellow { background: #ffbd2e; }
    .terminal-dot.green { background: #27c93f; }
    
    .terminal-title {
        color: #8b949e;
        font-size: 0.75rem;
        font-weight: 400;
        margin-left: 0.5rem;
    }
    
    .terminal-body {
        background: #0d1117;
        padding: 1rem;
        font-family: 'SF Mono', 'Courier New', monospace;
        font-size: 0.78rem;
        line-height: 1.6;
        max-height: 280px;
        overflow-y: auto;
        color: #e6edf3;
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    
    .terminal-body::-webkit-scrollbar {
        width: 4px;
    }
    
    .terminal-body::-webkit-scrollbar-track {
        background: #0d1117;
    }
    
    .terminal-body::-webkit-scrollbar-thumb {
        background: #30363d;
        border-radius: 2px;
    }
    
    /* Terminal color classes */
    .term-green { color: #7ee787; }
    .term-yellow { color: #ffd700; }
    .term-red { color: #ff7b72; }
    .term-cyan { color: #79c0ff; }
    .term-magenta { color: #d2a8ff; }
    .term-white { color: #e6edf3; }
    .term-gray { color: #8b949e; }
    .term-progress { color: #58a6ff; }
    .term-orange { color: #ffa657; }
    
    /* Mutation summary table */
    .mutation-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.85rem;
    }
    
    .mutation-table thead th {
        background: #f6f8fa;
        color: #24292f;
        font-weight: 600;
        padding: 0.5rem 0.75rem;
        text-align: left;
        border-bottom: 1px solid #d0d7de;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .mutation-table tbody td {
        padding: 0.5rem 0.75rem;
        border-bottom: 1px solid #f0f0f0;
        color: #24292f;
    }
    
    .mutation-table tbody tr:hover {
        background: #f6f8fa;
    }
    
    .mutation-table .position {
        color: #0969da;
        font-weight: 500;
    }
    
    .mutation-table .mutation {
        font-family: 'SF Mono', 'Courier New', monospace;
        color: #24292f;
    }
    
    .mutation-table .frequency {
        color: #24292f;
        font-weight: 500;
    }
    
    .mutation-table .frequency-bar {
        display: inline-block;
        height: 6px;
        border-radius: 3px;
        background: #2da44e;
        margin-left: 0.5rem;
        vertical-align: middle;
    }
    
    /* GitHub-style buttons */
    .stButton > button {
        background: #f6f8fa;
        color: #24292f;
        border: 1px solid #d0d7de;
        padding: 0.5rem 1.5rem;
        border-radius: 6px;
        font-weight: 500;
        font-size: 0.9rem;
        transition: all 0.15s ease;
    }
    
    .stButton > button:hover {
        background: #f0f2f4;
        border-color: #8b949e;
        transform: none;
        box-shadow: none;
    }
    
    .stButton > button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
    
    /* Status badges */
    .badge {
        display: inline-block;
        padding: 0.15rem 0.6rem;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 500;
    }
    
    .badge-success {
        background: #dafbe1;
        color: #116329;
    }
    
    .badge-running {
        background: #ddf4ff;
        color: #0550ae;
    }
    
    .badge-warning {
        background: #fff8c5;
        color: #9a6700;
    }
    
    .badge-danger {
        background: #ffe3e6;
        color: #a0111f;
    }
    
    .badge-neutral {
        background: #f6f8fa;
        color: #57606a;
    }
    
    /* Sidebar */
    .sidebar .stMarkdown {
        color: #24292f;
    }
    
    .sidebar .stTextInput label,
    .sidebar .stNumberInput label {
        color: #24292f;
        font-weight: 500;
        font-size: 0.8rem;
    }
    
    .sidebar .stTextInput input,
    .sidebar .stNumberInput input {
        border-radius: 6px;
        border: 1px solid #d0d7de;
        padding: 0.4rem 0.75rem;
        font-size: 0.9rem;
        background: #ffffff;
    }
    
    .sidebar .stTextInput input:focus,
    .sidebar .stNumberInput input:focus {
        border-color: #0969da;
        box-shadow: 0 0 0 3px rgba(9, 105, 218, 0.15);
    }
    
    /* Status indicator */
    .status-indicator {
        padding: 0.5rem 0.75rem;
        border-radius: 6px;
        background: #f6f8fa;
        border: 1px solid #d0d7de;
        margin: 0.5rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .status-indicator .badge {
        flex-shrink: 0;
    }
    
    /* Dataframe */
    .stDataFrame {
        border: 1px solid #d0d7de !important;
        border-radius: 6px !important;
        overflow: hidden !important;
    }
    
    .stDataFrame thead tr th {
        background-color: #f6f8fa !important;
        color: #24292f !important;
        font-weight: 600 !important;
        font-size: 0.8rem !important;
        padding: 0.5rem 0.75rem !important;
        border-bottom: 1px solid #d0d7de !important;
    }
    
    .stDataFrame tbody tr td {
        padding: 0.5rem 0.75rem !important;
        font-size: 0.85rem !important;
        border-bottom: 1px solid #f0f0f0 !important;
    }
    
    .stDataFrame tbody tr:hover {
        background-color: #f6f8fa !important;
    }
    
    /* Footer */
    .footer {
        margin-top: 2rem;
        padding: 1.5rem 0rem 0.5rem 0rem;
        text-align: center;
        color: #8b949e;
        font-size: 0.75rem;
        border-top: 1px solid #d0d7de;
    }
    
    .footer strong {
        color: #57606a;
        font-weight: 500;
    }
    
    /* Hide Streamlit's default header */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Responsive */
    @media (max-width: 768px) {
        .header-title {
            font-size: 1.8rem;
        }
        .metric-value {
            font-size: 1.2rem;
        }
        .terminal-body {
            font-size: 0.7rem;
            max-height: 200px;
        }
        .header-container {
            padding: 1.25rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'analysis_running' not in st.session_state:
    st.session_state.analysis_running = False
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'analysis_output' not in st.session_state:
    st.session_state.analysis_output = ""
if 'terminal_lines' not in st.session_state:
    st.session_state.terminal_lines = []
if 'has_results' not in st.session_state:
    st.session_state.has_results = False

# Header - Elegant gradient from Code 1
st.markdown("""
<div class="header-container">
    <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap;">
        <div>
            <h1 class="header-title">Prahari <span>· Genomic Surveillance</span></h1>
            <p class="header-subtitle">Real-time viral sequence analysis and mutation detection · <strong>v0.1.0</strong></p>
        </div>
        <div style="display: flex; gap: 0.5rem; align-items: center; margin-top: 0.25rem;">
            <span class="header-badge">Dengue</span>
            <span class="header-badge">Zika</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### Configuration")
    
    data_dir = st.text_input("Data Directory", value="data/")
    ref_file = st.text_input("Reference File", value="ref.fasta")
    max_samples = st.number_input("Max Samples", min_value=1, max_value=1000, value=50)
    
    st.markdown("---")
    
    run_button = st.button(
        "Run Analysis",
        use_container_width=True,
        disabled=st.session_state.analysis_running
    )
    
    if run_button:
        st.session_state.analysis_running = True
        st.session_state.analysis_complete = False
        st.session_state.analysis_output = ""
        st.session_state.terminal_lines = []
        st.session_state.has_results = False
        
        try:
            cmd = [
                "python", "-m", "prahari.cli.main", "analyze",
                data_dir,
                "--reference", ref_file,
                "--max-samples", str(max_samples)
            ]
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                cwd=os.getcwd()
            )
            
            output_lines = []
            for line in iter(process.stdout.readline, ''):
                if line:
                    output_lines.append(line)
                    st.session_state.terminal_lines.append(line)
                    if len(st.session_state.terminal_lines) > 200:
                        st.session_state.terminal_lines = st.session_state.terminal_lines[-200:]
                    st.session_state.analysis_output = ''.join(st.session_state.terminal_lines)
            
            process.wait()
            
            if process.returncode == 0:
                st.session_state.analysis_complete = True
                st.session_state.has_results = True
            else:
                st.session_state.analysis_output += f"\nError: Process exited with code {process.returncode}"
            
        except Exception as e:
            st.session_state.analysis_output = f"Error: {str(e)}"
        
        st.session_state.analysis_running = False
        st.rerun()
    
    st.markdown("---")
    
    st.markdown("### Status")
    
    if st.session_state.analysis_running:
        status_text = '<div class="status-indicator"><span class="badge badge-running">Running</span><span style="color:#57606a;font-size:0.85rem;">Analysis in progress...</span></div>'
    elif st.session_state.analysis_complete:
        status_text = '<div class="status-indicator"><span class="badge badge-success">Complete</span><span style="color:#57606a;font-size:0.85rem;">Analysis finished successfully</span></div>'
    elif st.session_state.analysis_output and not st.session_state.analysis_complete:
        status_text = '<div class="status-indicator"><span class="badge badge-danger">Failed</span><span style="color:#57606a;font-size:0.85rem;">Analysis encountered errors</span></div>'
    else:
        status_text = '<div class="status-indicator"><span class="badge badge-neutral">Ready</span><span style="color:#57606a;font-size:0.85rem;">Configure and run analysis</span></div>'
    
    st.markdown(status_text, unsafe_allow_html=True)
    
    if st.session_state.analysis_complete:
        st.markdown("---")
        if st.button("Clear Results", use_container_width=True):
            reports_dir = Path("reports")
            if reports_dir.exists():
                for file in reports_dir.glob("*"):
                    file.unlink()
            st.session_state.analysis_complete = False
            st.session_state.analysis_output = ""
            st.session_state.terminal_lines = []
            st.session_state.has_results = False
            st.rerun()

# Terminal Output
if st.session_state.analysis_output:
    terminal_display = st.session_state.analysis_output
    
    # Clean up any stray div tags from the output
    terminal_display = terminal_display.replace('</div>', '').replace('<div>', '')
    
    colored_lines = []
    for line in terminal_display.split('\n'):
        if 'ERROR' in line or 'Error' in line or 'error' in line:
            line = f'<span class="term-red">{line}</span>'
        elif 'WARNING' in line or 'Warning' in line or 'warning' in line:
            line = f'<span class="term-yellow">{line}</span>'
        elif 'INFO' in line or 'info' in line:
            line = f'<span class="term-cyan">{line}</span>'
        elif 'SUCCESS' in line or 'success' in line or 'Complete' in line or 'complete' in line:
            line = f'<span class="term-green">{line}</span>'
        elif 'Found' in line and 'mutations' in line:
            line = f'<span class="term-magenta">{line}</span>'
        elif 'progress' in line.lower() or '%' in line:
            line = f'<span class="term-progress">{line}</span>'
        elif 'Loaded' in line and 'sequences' in line:
            line = f'<span class="term-green">{line}</span>'
        elif 'clades' in line.lower():
            line = f'<span class="term-orange">{line}</span>'
        elif 'connections' in line.lower():
            line = f'<span class="term-cyan">{line}</span>'
        colored_lines.append(line)
    
    colored_output = '\n'.join(colored_lines)
    
    st.markdown(f"""
    <div class="terminal-wrapper">
        <div class="terminal-container">
            <div class="terminal-header">
                <span class="terminal-dot red"></span>
                <span class="terminal-dot yellow"></span>
                <span class="terminal-dot green"></span>
                <span class="terminal-title">prahari analysis output</span>
            </div>
            <div class="terminal-body">
                {colored_output}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Results Section
if st.session_state.has_results or st.session_state.analysis_complete:
    reports_dir = Path("reports")
    
    if reports_dir.exists():
        # Load data
        stats = {}
        frequencies = {}
        hubs = []
        
        stats_file = reports_dir / "graph_stats.json"
        if stats_file.exists():
            with open(stats_file) as f:
                stats = json.load(f)
        
        freq_file = reports_dir / "frequencies.json"
        if freq_file.exists():
            with open(freq_file) as f:
                frequencies = json.load(f)
        
        hubs_file = reports_dir / "hubs.json"
        if hubs_file.exists():
            with open(hubs_file) as f:
                hubs = json.load(f)
        
        if stats:
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-label">Samples</div>
                    <div class="metric-value">{stats.get('nodes', 0)}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-label">Connections</div>
                    <div class="metric-value">{stats.get('edges', 0)}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-label">Components</div>
                    <div class="metric-value">{stats.get('components', 0)}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                clustering = stats.get('avg_clustering', 0)
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-label">Clustering</div>
                    <div class="metric-value">{clustering:.3f}</div>
                </div>
                """, unsafe_allow_html=True)
            
            # MUTATION SUMMARY
            if frequencies:
                st.markdown("### MUTATION SUMMARY")
                
                table_html = """
                <table class="mutation-table">
                    <thead>
                        <tr>
                            <th>Position</th>
                            <th>Mutation</th>
                            <th>Frequency</th>
                        </tr>
                    </thead>
                    <tbody>
                """
                
                total_samples = stats.get('nodes', 1)
                for i, (mut, freq) in enumerate(list(frequencies.items())[:10]):
                    position = mut.split('->')[0].strip()
                    percentage = (freq / total_samples) * 100
                    bar_width = min(percentage * 2, 100)
                    
                    table_html += f"""
                        <tr>
                            <td class="position">{position}</td>
                            <td class="mutation">{mut}</td>
                            <td class="frequency">
                                {freq} / {total_samples} ({percentage:.1f}%)
                                <span class="frequency-bar" style="width:{bar_width}px;"></span>
                            </td>
                        </tr>
                    """
                
                table_html += """
                    </tbody>
                </table>
                """
                
                st.markdown(table_html, unsafe_allow_html=True)
            
            # Network visualization
            img_path = reports_dir / "mutations_network.png"
            if img_path.exists():
                st.markdown("### Network")
                img = Image.open(img_path)
                st.image(img, use_container_width=True)
            
            # Two column layout
            col1, col2 = st.columns([3, 2])
            
            with col1:
                st.markdown("### All Mutations")
                if frequencies:
                    df_freq = pd.DataFrame(list(frequencies.items()), columns=["Mutation", "Frequency"])
                    df_freq = df_freq.sort_values("Frequency", ascending=False)
                    st.dataframe(
                        df_freq,
                        use_container_width=True,
                        hide_index=True
                    )
            
            with col2:
                st.markdown("### Top Hubs")
                if hubs:
                    df_hubs = pd.DataFrame(hubs)
                    if not df_hubs.empty:
                        st.dataframe(
                            df_hubs[["sample", "degree", "centrality"]],
                            use_container_width=True,
                            hide_index=True
                        )
                
                st.markdown("### Graph Statistics")
                if stats:
                    stats_items = [
                        ("Density", f"{stats.get('density', 0):.4f}"),
                        ("Components", stats.get('components', 0)),
                        ("Clustering", f"{stats.get('avg_clustering', 0):.4f}")
                    ]
                    for label, value in stats_items:
                        st.markdown(f"**{label}:** {value}")
            
            # Export
            st.markdown("---")
            st.markdown("### Export")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if freq_file.exists():
                    with open(freq_file) as f:
                        st.download_button(
                            label="Frequencies",
                            data=f.read(),
                            file_name="frequencies.json",
                            mime="application/json",
                            use_container_width=True
                        )
            
            with col2:
                if stats_file.exists():
                    with open(stats_file) as f:
                        st.download_button(
                            label="Statistics",
                            data=f.read(),
                            file_name="graph_stats.json",
                            mime="application/json",
                            use_container_width=True
                        )
            
            with col3:
                if hubs_file.exists():
                    with open(hubs_file) as f:
                        st.download_button(
                            label="Hubs",
                            data=f.read(),
                            file_name="hubs.json",
                            mime="application/json",
                            use_container_width=True
                        )

# Footer
st.markdown("""
<div class="footer">
    <strong>Prahari</strong> — Genomic Surveillance Tool
</div>
""", unsafe_allow_html=True)

# Auto-refresh while running
if st.session_state.analysis_running:
    time.sleep(0.5)
    st.rerun()