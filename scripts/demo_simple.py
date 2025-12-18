"""
Simple Demo Walkthrough using Playwright Sync API
"""
import time
from playwright.sync_api import sync_playwright

FRONTEND_URL = "http://localhost:3020"

TEST_MOLECULES = [
    ("Ethanol", "CCO", "Simple alcohol - LOW toxicity expected"),
    ("Benzene", "c1ccccc1", "Known carcinogen - HIGH toxicity expected"),
    ("Aspirin", "CC(=O)Oc1ccccc1C(=O)O", "Pain reliever - MODERATE toxicity"),
    ("Caffeine", "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "Stimulant - LOW-MODERATE toxicity"),
]

def show_overlay(page, title, message, duration=3):
    """Show explanatory overlay."""
    js = f"""
    (() => {{
        const existing = document.getElementById('demo-overlay');
        if (existing) existing.remove();
        const div = document.createElement('div');
        div.id = 'demo-overlay';
        div.innerHTML = `
            <div style="position:fixed;top:20px;left:50%;transform:translateX(-50%);
                background:linear-gradient(135deg,#667eea,#764ba2);color:white;
                padding:20px 40px;border-radius:12px;z-index:10000;text-align:center;
                box-shadow:0 10px 40px rgba(0,0,0,0.3);max-width:600px;">
                <h2 style="margin:0 0 10px 0;font-size:1.4em;">{title}</h2>
                <p style="margin:0;opacity:0.9;">{message}</p>
            </div>`;
        document.body.appendChild(div);
    }})();
    """
    page.evaluate(js)
    time.sleep(duration)
    page.evaluate("document.getElementById('demo-overlay')?.remove();")

def main():
    print("🚀 Starting Pocket Toxicologist Demo...")
    print(f"   URL: {FRONTEND_URL}")
    print("-" * 50)
    
    with sync_playwright() as p:
        print("📱 Launching browser...")
        browser = p.chromium.launch(headless=False, args=["--start-maximized"])
        context = browser.new_context(viewport={"width": 1400, "height": 900})
        page = context.new_page()
        
        print("🌐 Opening frontend...")
        page.goto(FRONTEND_URL, wait_until="networkidle")
        time.sleep(1)
        
        # Intro overlays
        show_overlay(page, "🧪 The Pocket Toxicologist", 
                    "AI-powered molecular toxicity prediction using Graph Neural Networks", 4)
        
        show_overlay(page, "📊 How It Works",
                    "Enter SMILES → GNN analyzes structure → Get predictions for 12 Tox21 endpoints", 4)
        
        # Test each molecule
        for i, (name, smiles, desc) in enumerate(TEST_MOLECULES, 1):
            print(f"🔬 Testing {i}/{len(TEST_MOLECULES)}: {name}")
            
            show_overlay(page, f"🔬 Test {i}: {name}", desc, 3)
            
            # Find and fill input
            input_box = page.locator('input[type="text"]').first
            input_box.click()
            input_box.fill("")
            
            # Type with effect
            for char in smiles:
                input_box.type(char, delay=80)
            
            time.sleep(0.5)
            
            show_overlay(page, "🧠 Analyzing...", f"GNN processing: {smiles}", 1.5)
            
            # Click predict
            page.locator("button", has_text="Predict").first.click()
            time.sleep(2)
            
            show_overlay(page, "✅ Results!", 
                        "Toxicity predictions for 12 endpoints shown below", 3)
        
        # Final summary
        show_overlay(page, "🎉 Demo Complete!",
                    "FastAPI + React + ToxGCN working end-to-end!", 4)
        
        show_overlay(page, "🛠️ Tech Stack",
                    "PyTorch Geometric • FastAPI • React+TypeScript • RDKit • ~9ms latency", 4)
        
        show_overlay(page, "👆 Try It Yourself!",
                    "Browser stays open - enter any SMILES to test!", 3)
        
        print("-" * 50)
        print("✅ Demo complete! Browser open for manual testing.")
        print("   Press Ctrl+C to close.")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Closing...")
        finally:
            browser.close()

if __name__ == "__main__":
    main()

