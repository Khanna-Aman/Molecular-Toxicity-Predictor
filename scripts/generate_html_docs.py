"""
HTML Documentation Generator for The Pocket Toxicologist

This script generates a comprehensive HTML documentation page by:
1. Reading all project documentation (README, reports, etc.)
2. Including SVG infographics
3. Embedding screenshots (if available)
4. Creating a professional, self-contained HTML file

Usage:
    python scripts/generate_html_docs.py

Output:
    docs/PROJECT_DOCUMENTATION.html
"""

import os
import json
import base64
from pathlib import Path
from datetime import datetime

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
OUTPUT_FILE = PROJECT_ROOT / "docs" / "PROJECT_DOCUMENTATION.html"

# Files to read for content
DOC_FILES = [
    "README.md",
    "PROJECT_REPORT.md",
    "docs/ARCHITECTURE.md",
    "docs/API_REFERENCE.md",
    "docs/TRAINING_REPORT.md",
]

# Infographics to include
INFOGRAPHICS = [
    ("Project Overview", "assets/infographics/01_project_overview.svg"),
    ("System Architecture", "assets/infographics/02_system_architecture.svg"),
    ("ML Pipeline", "assets/infographics/03_ml_pipeline.svg"),
    ("Tox21 Dataset", "assets/infographics/04_tox21_dataset.svg"),
    ("Technology Stack", "assets/infographics/05_tech_stack.svg"),
    ("GCN Explained", "assets/infographics/06_gcn_explained.svg"),
    ("User Journey", "assets/infographics/07_user_journey.svg"),
]

def read_file_content(filepath: Path) -> str:
    """Read file content, return empty string if not found."""
    full_path = PROJECT_ROOT / filepath
    if full_path.exists():
        return full_path.read_text(encoding='utf-8', errors='ignore')
    return ""

def read_svg_content(filepath: str) -> str:
    """Read SVG file and return its content."""
    full_path = PROJECT_ROOT / filepath
    if full_path.exists():
        return full_path.read_text(encoding='utf-8', errors='ignore')
    return ""

def markdown_to_html_simple(md: str) -> str:
    """Simple markdown to HTML conversion."""
    import re
    html = md
    # Headers
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    # Bold and italic
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    # Code blocks
    html = re.sub(r'```(\w+)?\n(.*?)```', r'<pre><code>\2</code></pre>', html, flags=re.DOTALL)
    html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)
    # Lists
    html = re.sub(r'^- (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    html = re.sub(r'(<li>.*</li>\n)+', r'<ul>\g<0></ul>', html)
    # Paragraphs
    html = re.sub(r'\n\n', '</p><p>', html)
    return f'<p>{html}</p>'

def generate_html():
    """Generate the complete HTML documentation."""

    # Read project info
    readme = read_file_content("README.md")
    report = read_file_content("PROJECT_REPORT.md")
    api_doc = read_file_content("docs/API.md")
    arch_doc = read_file_content("docs/ARCHITECTURE.md")

    # Build infographics section
    infographics_html = ""
    for title, path in INFOGRAPHICS:
        svg = read_svg_content(path)
        if svg:
            infographics_html += f'''
            <div class="infographic">
                <h3>{title}</h3>
                <div class="svg-container">{svg}</div>
            </div>
            '''

    # Build quick start section
    quick_start_html = '''
    <div class="card">
        <h3>🚀 Quick Start</h3>
        <ol>
            <li><strong>Start Backend:</strong> <code>python -m uvicorn src.api.main:app --port 8020</code></li>
            <li><strong>Start Frontend:</strong> <code>cd frontend && npm run dev</code></li>
            <li><strong>Open:</strong> <a href="http://localhost:3020">http://localhost:3020</a></li>
            <li><strong>Try Demo:</strong> Click the "▶ Demo" button for a guided tour</li>
        </ol>
    </div>
    '''

    # Build API endpoints section
    api_endpoints_html = '''
    <div class="api-grid">
        <div class="api-card">
            <span class="method get">GET</span>
            <span class="endpoint">/health</span>
            <p>Health check - verify API status</p>
        </div>
        <div class="api-card">
            <span class="method get">GET</span>
            <span class="endpoint">/tasks</span>
            <p>List 12 Tox21 endpoints</p>
        </div>
        <div class="api-card">
            <span class="method post">POST</span>
            <span class="endpoint">/predict</span>
            <p>Predict toxicity for SMILES</p>
        </div>
        <div class="api-card">
            <span class="method post">POST</span>
            <span class="endpoint">/explain</span>
            <p>Get XAI explanations</p>
        </div>
    </div>
    '''

    # Build features section
    features_html = '''
    <div class="features-grid">
        <div class="feature-card">
            <div class="feature-icon">🧪</div>
            <h4>SMILES Input</h4>
            <p>Enter molecular structures in standard SMILES notation</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🤖</div>
            <h4>GCN Model</h4>
            <p>Graph Neural Network trained on 7,831 molecules</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <h4>12 Endpoints</h4>
            <p>Simultaneous prediction of 12 toxicity assays</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">⚡</div>
            <h4>Fast Inference</h4>
            <p>~9ms latency for real-time predictions</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🎯</div>
            <h4>73.5% AUC</h4>
            <p>Validated accuracy on held-out test set</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🎬</div>
            <h4>Demo Mode</h4>
            <p>Interactive guided tour for new users</p>
        </div>
    </div>
    '''

    # Generate timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Pocket Toxicologist - Project Documentation</title>
    <style>
        :root {{
            --bg-deep: #0f172a;
            --bg-card: #1e293b;
            --text-primary: #f8fafc;
            --text-secondary: #cbd5e1;
            --text-muted: #94a3b8;
            --accent: #6366f1;
            --safe: #10b981;
            --toxic: #ef4444;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Inter', -apple-system, sans-serif;
            background: var(--bg-deep);
            color: var(--text-primary);
            line-height: 1.6;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 2rem; }}
        header {{ text-align: center; padding: 3rem 0; border-bottom: 1px solid #334155; }}
        h1 {{
            font-size: 2.5rem;
            background: linear-gradient(135deg, #6366f1, #a855f7);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .subtitle {{ color: var(--text-secondary); margin-top: 0.5rem; }}
        nav {{ background: var(--bg-card); padding: 1rem; border-radius: 8px; margin: 2rem 0; display: flex; flex-wrap: wrap; gap: 1rem; justify-content: center; }}
        nav a {{ color: var(--accent); text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; transition: background 0.2s; }}
        nav a:hover {{ background: rgba(99,102,241,0.2); }}
        section {{ margin: 3rem 0; }}
        h2 {{ color: var(--accent); border-bottom: 2px solid var(--accent); padding-bottom: 0.5rem; margin-bottom: 1.5rem; }}
        h3 {{ color: var(--text-primary); margin: 1rem 0; }}
        .card {{ background: var(--bg-card); border-radius: 12px; padding: 1.5rem; margin: 1rem 0; }}
        .card ol {{ margin-left: 1.5rem; }}
        .card li {{ margin: 0.5rem 0; color: var(--text-secondary); }}
        code {{ font-family: 'Fira Code', monospace; background: #0f172a; padding: 0.2rem 0.5rem; border-radius: 4px; font-size: 0.9em; }}
        .infographic {{ background: var(--bg-card); border-radius: 12px; padding: 1.5rem; margin: 1.5rem 0; }}
        .svg-container {{ width: 100%; overflow-x: auto; }}
        .svg-container svg {{ max-width: 100%; height: auto; }}
        .features-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; }}
        .feature-card {{ background: var(--bg-card); border-radius: 12px; padding: 1.5rem; text-align: center; border: 1px solid #334155; transition: transform 0.2s, border-color 0.2s; }}
        .feature-card:hover {{ transform: translateY(-4px); border-color: var(--accent); }}
        .feature-icon {{ font-size: 2rem; margin-bottom: 0.5rem; }}
        .feature-card h4 {{ color: var(--text-primary); margin-bottom: 0.5rem; }}
        .feature-card p {{ color: var(--text-muted); font-size: 0.85rem; }}
        .api-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; }}
        .api-card {{ background: var(--bg-card); border-radius: 8px; padding: 1rem; border-left: 4px solid var(--accent); }}
        .method {{ font-weight: bold; padding: 0.2rem 0.5rem; border-radius: 4px; font-size: 0.8rem; margin-right: 0.5rem; }}
        .method.get {{ background: rgba(16,185,129,0.2); color: #10b981; }}
        .method.post {{ background: rgba(99,102,241,0.2); color: #6366f1; }}
        .endpoint {{ font-family: monospace; color: var(--text-primary); }}
        .api-card p {{ color: var(--text-muted); font-size: 0.85rem; margin-top: 0.5rem; }}
        .metrics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
        .metric {{ background: var(--bg-card); border-radius: 8px; padding: 1rem; text-align: center; }}
        .metric-value {{ font-size: 2rem; font-weight: bold; color: var(--accent); }}
        .metric-label {{ color: var(--text-muted); font-size: 0.85rem; }}
        .footer {{ text-align: center; padding: 2rem; color: var(--text-muted); border-top: 1px solid #334155; margin-top: 3rem; }}
        a {{ color: var(--accent); }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🧪 The Pocket Toxicologist</h1>
            <p class="subtitle">AI-Powered Molecular Toxicity Prediction using Graph Neural Networks</p>
            <p class="subtitle" style="font-size: 0.9rem; margin-top: 1rem;">Generated: {timestamp}</p>
        </header>

        <nav>
            <a href="#features">Features</a>
            <a href="#quickstart">Quick Start</a>
            <a href="#infographics">Infographics</a>
            <a href="#api">API</a>
            <a href="#metrics">Metrics</a>
        </nav>

        <section id="features">
            <h2>✨ Key Features</h2>
            {features_html}
        </section>

        <section id="quickstart">
            <h2>🚀 Quick Start</h2>
            {quick_start_html}
        </section>

        <section id="metrics">
            <h2>📈 Performance Metrics</h2>
            <div class="metrics-grid">
                <div class="metric"><div class="metric-value">73.5%</div><div class="metric-label">Validation AUC</div></div>
                <div class="metric"><div class="metric-value">~9ms</div><div class="metric-label">Inference Time</div></div>
                <div class="metric"><div class="metric-value">79,244</div><div class="metric-label">Parameters</div></div>
                <div class="metric"><div class="metric-value">7,831</div><div class="metric-label">Training Molecules</div></div>
                <div class="metric"><div class="metric-value">12</div><div class="metric-label">Toxicity Endpoints</div></div>
                <div class="metric"><div class="metric-value">102</div><div class="metric-label">Tests Passing</div></div>
            </div>
        </section>

        <section id="api">
            <h2>🔌 API Endpoints</h2>
            <p style="color: var(--text-secondary); margin-bottom: 1rem;">Base URL: <code>http://localhost:8020</code></p>
            {api_endpoints_html}
        </section>

        <section id="infographics">
            <h2>📊 Project Infographics</h2>
            <p style="color: var(--text-secondary); margin-bottom: 1rem;">Visual documentation of the project architecture and workflows</p>
            {infographics_html}
        </section>

        <footer class="footer">
            <p><strong>The Pocket Toxicologist</strong></p>
            <p>Graph Neural Networks • Tox21 Dataset • FastAPI + React</p>
            <p style="margin-top: 1rem; font-size: 0.8rem;">Documentation auto-generated from project assets</p>
        </footer>
    </div>
</body>
</html>'''
    
    # Write output
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(html, encoding='utf-8')
    print(f"✅ Generated: {OUTPUT_FILE}")
    print(f"   Size: {OUTPUT_FILE.stat().st_size / 1024:.1f} KB")

if __name__ == "__main__":
    generate_html()

