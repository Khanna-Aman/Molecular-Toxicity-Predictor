"""
Minimal Demo Test - Debug version
"""
import time
import sys
from playwright.sync_api import sync_playwright

print("Starting minimal demo test...", flush=True)

FRONTEND_URL = "http://localhost:3020"

MOLECULES = [
    ("Ethanol", "CCO", "🍺 Safe alcohol"),
    ("Benzene", "c1ccccc1", "⚠️ Known carcinogen"),
]

def main():
    print(f"URL: {FRONTEND_URL}", flush=True)
    
    with sync_playwright() as p:
        print("Launching Chromium...", flush=True)
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.set_viewport_size({"width": 1400, "height": 900})
        
        print("Navigating to frontend...", flush=True)
        page.goto(FRONTEND_URL, wait_until="networkidle")
        print("Page loaded!", flush=True)
        
        # Show intro overlay
        page.evaluate("""
        (() => {
            const div = document.createElement('div');
            div.id = 'demo-overlay';
            div.innerHTML = `
                <div style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);
                    background:linear-gradient(135deg,#6366f1,#a855f7);color:white;
                    padding:40px 60px;border-radius:20px;z-index:10000;text-align:center;
                    box-shadow:0 25px 80px rgba(0,0,0,0.5);">
                    <h1 style="font-size:2.5em;margin:0;">🧪 The Pocket Toxicologist</h1>
                    <p style="margin-top:15px;opacity:0.9;">Automated Demo Starting...</p>
                </div>`;
            document.body.appendChild(div);
        })();
        """)
        time.sleep(3)
        page.evaluate("document.getElementById('demo-overlay')?.remove();")
        
        for name, smiles, desc in MOLECULES:
            print(f"Testing: {name} ({smiles})", flush=True)
            
            # Show molecule card
            page.evaluate(f"""
            (() => {{
                const div = document.createElement('div');
                div.id = 'demo-overlay';
                div.innerHTML = `
                    <div style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);
                        background:linear-gradient(135deg,#6366f1,#a855f7);color:white;
                        padding:30px 50px;border-radius:16px;z-index:10000;text-align:center;
                        box-shadow:0 20px 60px rgba(0,0,0,0.4);">
                        <div style="font-size:2em;margin-bottom:10px;">{desc}</div>
                        <h2 style="font-size:1.8em;margin:0;">{name}</h2>
                        <code style="display:block;margin-top:15px;background:rgba(0,0,0,0.3);
                            padding:8px 16px;border-radius:8px;">{smiles}</code>
                    </div>`;
                document.body.appendChild(div);
            }})();
            """)
            time.sleep(2.5)
            page.evaluate("document.getElementById('demo-overlay')?.remove();")
            
            # Type SMILES
            input_box = page.locator('input[type="text"]').first
            input_box.click()
            input_box.fill("")
            for char in smiles:
                input_box.type(char, delay=80)
            time.sleep(0.5)
            
            # Click predict
            page.locator("button", has_text="Predict").first.click()
            print(f"  Prediction requested...", flush=True)
            time.sleep(2)
            
            # Show result highlight
            page.evaluate(f"""
            (() => {{
                const div = document.createElement('div');
                div.id = 'demo-overlay';
                div.innerHTML = `
                    <div style="position:fixed;top:20px;left:50%;transform:translateX(-50%);
                        background:#10b981;color:white;padding:12px 30px;border-radius:10px;
                        z-index:10000;box-shadow:0 10px 30px rgba(0,0,0,0.3);">
                        ✅ Results for <strong>{name}</strong> - Check predictions below!
                    </div>`;
                document.body.appendChild(div);
            }})();
            """)
            time.sleep(3)
            page.evaluate("document.getElementById('demo-overlay')?.remove();")
            time.sleep(1)
        
        # Final overlay
        page.evaluate("""
        (() => {
            const div = document.createElement('div');
            div.id = 'demo-overlay';
            div.innerHTML = `
                <div style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);
                    background:linear-gradient(135deg,#10b981,#059669);color:white;
                    padding:40px 60px;border-radius:20px;z-index:10000;text-align:center;
                    box-shadow:0 25px 80px rgba(0,0,0,0.5);">
                    <h1 style="font-size:2.5em;margin:0;">✅ Demo Complete!</h1>
                    <p style="margin-top:15px;opacity:0.9;">Try it yourself - browser stays open</p>
                </div>`;
            document.body.appendChild(div);
        })();
        """)
        time.sleep(4)
        page.evaluate("document.getElementById('demo-overlay')?.remove();")
        
        print("Demo complete! Browser staying open...", flush=True)
        print("Press Ctrl+C to close.", flush=True)
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Closing...", flush=True)
        finally:
            browser.close()

if __name__ == "__main__":
    main()

