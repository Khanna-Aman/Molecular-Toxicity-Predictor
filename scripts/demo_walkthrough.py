"""
Interactive Demo Walkthrough for The Pocket Toxicologist

This script creates an automated browser demo that:
1. Opens the web interface
2. Demonstrates features with test molecules
3. Shows explanatory popups at each step
4. Showcases the working MVP

Requirements:
    pip install playwright
    playwright install chromium

Usage:
    python scripts/demo_walkthrough.py
"""

import asyncio
import time
from playwright.async_api import async_playwright, Page

# Demo configuration
FRONTEND_URL = "http://localhost:3020"
DEMO_SPEED = 1.5  # Seconds between actions (adjust for presentation)

# Test molecules for demo
TEST_MOLECULES = [
    {
        "name": "Ethanol (Safe)",
        "smiles": "CCO",
        "description": "Simple alcohol - commonly found in beverages. Expected: LOW toxicity.",
    },
    {
        "name": "Benzene (Toxic)",
        "smiles": "c1ccccc1",
        "description": "Known carcinogen - industrial solvent. Expected: HIGH toxicity.",
    },
    {
        "name": "Aspirin (Pharmaceutical)",
        "smiles": "CC(=O)Oc1ccccc1C(=O)O",
        "description": "Common pain reliever. Expected: MODERATE toxicity at high doses.",
    },
    {
        "name": "Caffeine (Stimulant)",
        "smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
        "description": "Found in coffee and tea. Expected: LOW-MODERATE toxicity.",
    },
]


async def show_overlay(page: Page, title: str, message: str, duration: float = 3.0):
    """Inject and display an explanatory overlay on the page."""
    overlay_html = f"""
    (function() {{
        // Remove existing overlay
        const existing = document.getElementById('demo-overlay');
        if (existing) existing.remove();
        
        // Create overlay
        const overlay = document.createElement('div');
        overlay.id = 'demo-overlay';
        overlay.innerHTML = `
            <div style="
                position: fixed;
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px 40px;
                border-radius: 12px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.3);
                z-index: 10000;
                max-width: 600px;
                text-align: center;
                animation: slideDown 0.5s ease-out;
            ">
                <h2 style="margin: 0 0 10px 0; font-size: 1.4em;">{title}</h2>
                <p style="margin: 0; opacity: 0.9; font-size: 1.1em;">{message}</p>
            </div>
            <style>
                @keyframes slideDown {{
                    from {{ opacity: 0; transform: translateX(-50%) translateY(-20px); }}
                    to {{ opacity: 1; transform: translateX(-50%) translateY(0); }}
                }}
            </style>
        `;
        document.body.appendChild(overlay);
        
        // Auto-remove after duration
        setTimeout(() => {{
            overlay.style.transition = 'opacity 0.5s';
            overlay.style.opacity = '0';
            setTimeout(() => overlay.remove(), 500);
        }}, {int(duration * 1000)});
    }})();
    """
    await page.evaluate(overlay_html)
    await asyncio.sleep(duration)


async def highlight_element(page: Page, selector: str, duration: float = 1.5):
    """Highlight an element with a pulsing border."""
    highlight_js = f"""
    (function() {{
        const el = document.querySelector('{selector}');
        if (!el) return;
        
        el.style.transition = 'box-shadow 0.3s';
        el.style.boxShadow = '0 0 0 4px #667eea, 0 0 20px rgba(102, 126, 234, 0.5)';
        
        setTimeout(() => {{
            el.style.boxShadow = '';
        }}, {int(duration * 1000)});
    }})();
    """
    await page.evaluate(highlight_js)


async def type_with_effect(page: Page, selector: str, text: str, delay: int = 50):
    """Type text with a typewriter effect."""
    await page.click(selector)
    await page.fill(selector, "")  # Clear first
    for char in text:
        await page.type(selector, char, delay=delay)


async def run_demo():
    """Main demo walkthrough."""
    import sys
    print("🚀 Starting The Pocket Toxicologist Demo...", flush=True)
    print(f"   Frontend URL: {FRONTEND_URL}", flush=True)
    print(f"   Demo speed: {DEMO_SPEED}s between actions", flush=True)
    print("-" * 50, flush=True)
    sys.stdout.flush()

    async with async_playwright() as p:
        # Launch browser in non-headless mode for demo
        browser = await p.chromium.launch(
            headless=False,
            args=["--start-maximized"],
        )
        context = await browser.new_context(
            viewport={"width": 1400, "height": 900},
            no_viewport=True,
        )
        page = await context.new_page()

        try:
            # Step 1: Open the app
            print("📱 Opening web interface...")
            await page.goto(FRONTEND_URL)
            await asyncio.sleep(1)

            await show_overlay(
                page,
                "🧪 The Pocket Toxicologist",
                "AI-powered molecular toxicity prediction using Graph Neural Networks",
                duration=4,
            )

            await show_overlay(
                page,
                "📊 How It Works",
                "Enter a SMILES string → GNN analyzes molecular structure → Get toxicity predictions for 12 endpoints",
                duration=4,
            )

            # Step 2: Demo each test molecule
            for i, molecule in enumerate(TEST_MOLECULES, 1):
                print(f"🔬 Testing molecule {i}/{len(TEST_MOLECULES)}: {molecule['name']}")

                await show_overlay(
                    page,
                    f"🔬 Test {i}: {molecule['name']}",
                    molecule["description"],
                    duration=3,
                )

                # Highlight and fill input
                await highlight_element(page, 'input[type="text"]')
                await asyncio.sleep(0.5)

                # Type SMILES with effect
                await type_with_effect(
                    page, 'input[type="text"]', molecule["smiles"], delay=80
                )
                await asyncio.sleep(0.5)

                # Click predict button
                await show_overlay(
                    page,
                    "🧠 Analyzing...",
                    f"GNN processing: {molecule['smiles']}",
                    duration=1.5,
                )

                # Find and click the predict button
                predict_btn = page.locator("button", has_text="Predict")
                await predict_btn.click()

                # Wait for results
                await asyncio.sleep(2)

                # Show results explanation
                await show_overlay(
                    page,
                    "✅ Prediction Complete!",
                    f"Results show toxicity probability across 12 Tox21 endpoints. Response time: ~10ms",
                    duration=3,
                )

                await asyncio.sleep(DEMO_SPEED)

            # Step 3: Demo example molecules (click pre-built buttons)
            await show_overlay(
                page,
                "⚡ Quick Examples",
                "Users can also click pre-built example molecules for instant testing",
                duration=3,
            )

            # Click on example buttons if they exist
            example_buttons = page.locator(".example-btn, button:has-text('Ethanol')")
            if await example_buttons.count() > 0:
                await highlight_element(page, ".examples, .example-molecules")
                await asyncio.sleep(1)

            # Final summary
            await show_overlay(
                page,
                "🎉 Demo Complete!",
                "The Pocket Toxicologist MVP is fully functional: FastAPI backend + React frontend + ToxGCN model",
                duration=4,
            )

            # Show tech stack
            await show_overlay(
                page,
                "🛠️ Technology Stack",
                "PyTorch Geometric • FastAPI • React + TypeScript • RDKit • ~9ms latency",
                duration=4,
            )

            # Keep browser open for inspection
            await show_overlay(
                page,
                "👆 Try It Yourself!",
                "The browser will stay open. Enter any SMILES string to test the model.",
                duration=5,
            )

            print("-" * 50)
            print("✅ Demo walkthrough complete!")
            print("   Browser left open for manual testing.")
            print("   Press Ctrl+C to close.")

            # Keep browser open
            await asyncio.sleep(300)  # 5 minutes

        except KeyboardInterrupt:
            print("\n👋 Closing demo...")
        except Exception as e:
            print(f"❌ Error: {e}")
            raise
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(run_demo())

