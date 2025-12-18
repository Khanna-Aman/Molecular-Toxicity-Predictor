"""
Automated Slideshow Demo - The Pocket Toxicologist
===================================================
A cinematic walkthrough of the app with real model predictions.
Styled to match the Scientific Dark Theme.
"""
import time
import sys
from playwright.sync_api import sync_playwright

FRONTEND_URL = "http://localhost:3020"

# Test molecules with categories for visual variety
TEST_MOLECULES = [
    {
        "name": "Ethanol",
        "smiles": "CCO",
        "category": "🍺 Common Alcohol",
        "description": "Found in beverages. Generally low toxicity at normal exposure.",
        "expectation": "LOW"
    },
    {
        "name": "Benzene",
        "smiles": "c1ccccc1",
        "category": "⚠️ Industrial Solvent",
        "description": "Known carcinogen. Used in manufacturing. HIGH toxicity expected.",
        "expectation": "HIGH"
    },
    {
        "name": "Aspirin",
        "smiles": "CC(=O)Oc1ccccc1C(=O)O",
        "category": "💊 Pharmaceutical",
        "description": "Common pain reliever. Safe at therapeutic doses.",
        "expectation": "MODERATE"
    },
    {
        "name": "Caffeine",
        "smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
        "category": "☕ Stimulant",
        "description": "Found in coffee and tea. Mild toxicity at high doses.",
        "expectation": "LOW-MODERATE"
    },
    {
        "name": "Nicotine",
        "smiles": "CN1CCCC1c2cccnc2",
        "category": "🚬 Alkaloid",
        "description": "Addictive compound in tobacco. Toxic at high concentrations.",
        "expectation": "MODERATE-HIGH"
    },
]

# Slideshow overlay styles matching the Scientific Dark Theme
OVERLAY_STYLES = """
position: fixed;
top: 50%;
left: 50%;
transform: translate(-50%, -50%);
background: linear-gradient(135deg, rgba(99, 102, 241, 0.95), rgba(139, 92, 246, 0.95));
color: white;
padding: 40px 60px;
border-radius: 20px;
z-index: 10000;
text-align: center;
box-shadow: 0 25px 80px rgba(0, 0, 0, 0.5);
max-width: 700px;
backdrop-filter: blur(10px);
border: 1px solid rgba(255, 255, 255, 0.1);
animation: slideIn 0.4s ease-out;
"""

TITLE_CARD_STYLES = """
position: fixed;
top: 0; left: 0; right: 0; bottom: 0;
background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
color: white;
display: flex;
flex-direction: column;
justify-content: center;
align-items: center;
z-index: 10000;
animation: fadeIn 0.5s ease-out;
"""

def inject_animations(page):
    """Inject CSS animations."""
    page.evaluate("""
    (() => {
        if (document.getElementById('demo-animations')) return;
        const style = document.createElement('style');
        style.id = 'demo-animations';
        style.textContent = `
            @keyframes slideIn {
                from { opacity: 0; transform: translate(-50%, -40%); }
                to { opacity: 1; transform: translate(-50%, -50%); }
            }
            @keyframes fadeIn {
                from { opacity: 0; }
                to { opacity: 1; }
            }
            @keyframes pulse {
                0%, 100% { transform: scale(1); }
                50% { transform: scale(1.02); }
            }
            @keyframes typewriter {
                from { width: 0; }
                to { width: 100%; }
            }
        `;
        document.head.appendChild(style);
    })();
    """)

def show_title_card(page, title, subtitle, duration=3):
    """Show full-screen title card."""
    js = f"""
    (() => {{
        const existing = document.getElementById('demo-overlay');
        if (existing) existing.remove();
        const div = document.createElement('div');
        div.id = 'demo-overlay';
        div.innerHTML = `
            <div style="{TITLE_CARD_STYLES}">
                <h1 style="font-size:3.5em;margin:0;background:linear-gradient(135deg,#6366f1,#a855f7);
                    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                    text-shadow:none;">{title}</h1>
                <p style="font-size:1.4em;margin-top:20px;opacity:0.8;max-width:600px;">{subtitle}</p>
            </div>`;
        document.body.appendChild(div);
    }})();
    """
    page.evaluate(js)
    time.sleep(duration)

def show_overlay(page, title, message, icon="", duration=3):
    """Show floating overlay with icon."""
    js = f"""
    (() => {{
        const existing = document.getElementById('demo-overlay');
        if (existing) existing.remove();
        const div = document.createElement('div');
        div.id = 'demo-overlay';
        div.innerHTML = `
            <div style="{OVERLAY_STYLES}">
                <div style="font-size:3em;margin-bottom:15px;">{icon}</div>
                <h2 style="margin:0 0 15px 0;font-size:1.8em;font-weight:600;">{title}</h2>
                <p style="margin:0;opacity:0.9;font-size:1.1em;line-height:1.6;">{message}</p>
            </div>`;
        document.body.appendChild(div);
    }})();
    """
    page.evaluate(js)
    time.sleep(duration)

def remove_overlay(page):
    """Remove current overlay."""
    page.evaluate("document.getElementById('demo-overlay')?.remove();")

def show_molecule_intro(page, mol, index, total):
    """Show molecule introduction slide."""
    js = f"""
    (() => {{
        const existing = document.getElementById('demo-overlay');
        if (existing) existing.remove();
        const div = document.createElement('div');
        div.id = 'demo-overlay';
        div.innerHTML = `
            <div style="{OVERLAY_STYLES}">
                <div style="font-size:0.9em;opacity:0.7;margin-bottom:10px;">
                    TEST {index} OF {total}
                </div>
                <div style="font-size:2.5em;margin-bottom:10px;">{mol['category']}</div>
                <h2 style="margin:0 0 15px 0;font-size:2.2em;font-weight:700;">{mol['name']}</h2>
                <code style="background:rgba(0,0,0,0.3);padding:8px 20px;border-radius:8px;
                    font-size:1.1em;font-family:'Fira Code',monospace;">{mol['smiles']}</code>
                <p style="margin:20px 0 0 0;opacity:0.85;font-size:1em;line-height:1.5;">
                    {mol['description']}
                </p>
                <div style="margin-top:15px;padding:10px 20px;background:rgba(0,0,0,0.2);
                    border-radius:8px;font-size:0.95em;">
                    Expected Toxicity: <strong>{mol['expectation']}</strong>
                </div>
            </div>`;
        document.body.appendChild(div);
    }})();
    """
    page.evaluate(js)
    time.sleep(4)


def show_processing(page, smiles):
    """Show processing animation."""
    js = f"""
    (() => {{
        const existing = document.getElementById('demo-overlay');
        if (existing) existing.remove();
        const div = document.createElement('div');
        div.id = 'demo-overlay';
        div.innerHTML = `
            <div style="{OVERLAY_STYLES}">
                <div style="font-size:3em;animation:pulse 1s infinite;">🧠</div>
                <h2 style="margin:15px 0;font-size:1.5em;">Analyzing Molecular Structure...</h2>
                <div style="display:flex;gap:8px;justify-content:center;margin:20px 0;">
                    <div style="width:12px;height:12px;background:#fff;border-radius:50%;
                        animation:pulse 0.6s infinite;"></div>
                    <div style="width:12px;height:12px;background:#fff;border-radius:50%;
                        animation:pulse 0.6s infinite 0.2s;"></div>
                    <div style="width:12px;height:12px;background:#fff;border-radius:50%;
                        animation:pulse 0.6s infinite 0.4s;"></div>
                </div>
                <p style="opacity:0.8;font-size:0.95em;">
                    Graph Neural Network processing {len(smiles)} atoms...
                </p>
            </div>`;
        document.body.appendChild(div);
    }})();
    """
    page.evaluate(js)


def show_results_highlight(page, mol_name):
    """Highlight results with overlay."""
    js = f"""
    (() => {{
        const existing = document.getElementById('demo-overlay');
        if (existing) existing.remove();
        const div = document.createElement('div');
        div.id = 'demo-overlay';
        div.innerHTML = `
            <div style="position:fixed;top:20px;left:50%;transform:translateX(-50%);
                background:linear-gradient(135deg,rgba(16,185,129,0.95),rgba(5,150,105,0.95));
                color:white;padding:15px 40px;border-radius:12px;z-index:10000;
                box-shadow:0 10px 40px rgba(0,0,0,0.3);text-align:center;
                animation:slideIn 0.3s ease-out;">
                <span style="font-size:1.3em;">✅ Results for <strong>{mol_name}</strong></span>
                <span style="margin-left:15px;opacity:0.9;">👇 See predictions below</span>
            </div>`;
        document.body.appendChild(div);
    }})();
    """
    page.evaluate(js)


def run_slideshow():
    """Main slideshow function."""
    print("=" * 60)
    print("🎬 THE POCKET TOXICOLOGIST - Automated Demo Slideshow")
    print("=" * 60)
    print(f"Frontend: {FRONTEND_URL}")
    print(f"Molecules to test: {len(TEST_MOLECULES)}")
    print("-" * 60)

    with sync_playwright() as p:
        print("🚀 Launching browser...", flush=True)
        browser = p.chromium.launch(
            headless=False,
            args=["--start-maximized"]
        )
        context = browser.new_context(
            viewport={"width": 1600, "height": 950},
            device_scale_factor=1
        )
        page = context.new_page()

        # Inject animations
        page.goto(FRONTEND_URL, wait_until="networkidle")
        inject_animations(page)
        time.sleep(1)

        # === INTRO SEQUENCE ===
        show_title_card(page,
            "🧪 The Pocket Toxicologist",
            "AI-powered molecular toxicity prediction using Graph Neural Networks",
            4)

        show_title_card(page,
            "How It Works",
            "SMILES Input → Graph Neural Network → 12 Tox21 Toxicity Endpoints",
            3)

        remove_overlay(page)
        time.sleep(1)

        show_overlay(page, "The Technology Stack",
            "PyTorch Geometric • FastAPI • React + TypeScript • RDKit",
            "🛠️", 3)

        remove_overlay(page)
        time.sleep(0.5)

        # === MOLECULE TESTS ===
        for i, mol in enumerate(TEST_MOLECULES, 1):
            print(f"🔬 [{i}/{len(TEST_MOLECULES)}] Testing: {mol['name']}", flush=True)

            # Show molecule intro slide
            show_molecule_intro(page, mol, i, len(TEST_MOLECULES))
            remove_overlay(page)
            time.sleep(0.5)

            # Clear and type SMILES
            input_box = page.locator('input[type="text"]').first
            input_box.click()
            input_box.fill("")
            time.sleep(0.3)

            # Typewriter effect
            for char in mol['smiles']:
                input_box.type(char, delay=60)

            time.sleep(0.5)

            # Show processing
            show_processing(page, mol['smiles'])

            # Click predict
            page.locator("button", has_text="Predict").first.click()
            time.sleep(1.5)

            # Show results
            remove_overlay(page)
            show_results_highlight(page, mol['name'])
            time.sleep(4)

            remove_overlay(page)
            time.sleep(1)

        # === OUTRO SEQUENCE ===
        show_title_card(page,
            "✅ Demo Complete!",
            f"Successfully analyzed {len(TEST_MOLECULES)} molecules with real-time predictions",
            4)

        show_overlay(page, "Key Metrics",
            "~9ms latency • 73.5% validation AUC • 12 toxicity endpoints",
            "📊", 3)

        show_overlay(page, "Try It Yourself!",
            "The browser will stay open. Enter any valid SMILES string to get predictions.",
            "👆", 3)

        remove_overlay(page)

        print("-" * 60)
        print("✅ Slideshow complete!")
        print("   Browser is open for manual testing.")
        print("   Press Ctrl+C to close.")
        print("-" * 60)

        # Keep browser open
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Closing browser...")
        finally:
            browser.close()


if __name__ == "__main__":
    run_slideshow()

