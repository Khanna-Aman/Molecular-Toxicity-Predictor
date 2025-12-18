# Screenshot Capture Guide

This guide documents the screenshots needed for the project documentation.

## Required Screenshots

### 1. Main Interface (Empty State)
- **Filename**: `01_main_interface.png`
- **Description**: The main application interface before any prediction
- **URL**: http://localhost:3020
- **Elements to show**: Header, SMILES input, example buttons, Demo button

### 2. Model Info Panel
- **Filename**: `02_model_info.png`
- **Description**: Model information panel expanded
- **Action**: Click "ℹ️ Model" button
- **Elements to show**: Architecture, dataset, metrics

### 3. Prediction Results - Chart View
- **Filename**: `03_results_chart.png`
- **Description**: Prediction results with bar chart visualization
- **Action**: Enter "c1ccccc1" (Benzene) and click Predict
- **Elements to show**: Results summary, bar chart, latency

### 4. Prediction Results - Grid View
- **Filename**: `04_results_grid.png`
- **Description**: Prediction results with grid card view
- **Action**: Click grid view toggle (▦ button)
- **Elements to show**: 12 prediction cards, color coding

### 5. Demo Mode - Introduction
- **Filename**: `05_demo_intro.png`
- **Description**: Demo mode narrator card at start
- **Action**: Click "▶ Demo" button
- **Elements to show**: Narrator card, backdrop

### 6. Demo Mode - Typing Animation
- **Filename**: `06_demo_typing.png`
- **Description**: Demo mode showing SMILES being typed
- **Action**: Wait for typing step in demo
- **Elements to show**: Input highlight, narrator card

### 7. Demo Mode - Results
- **Filename**: `07_demo_results.png`
- **Description**: Demo mode showing prediction results
- **Action**: Wait for results step in demo
- **Elements to show**: Results highlight, narrator explanation

### 8. Prediction History
- **Filename**: `08_history.png`
- **Description**: Prediction history panel
- **Action**: Make several predictions, then click "📜 History"
- **Elements to show**: History list, SMILES, toxicity counts

### 9. Safe Molecule Example
- **Filename**: `09_safe_molecule.png`
- **Description**: Results for a safe molecule (Ethanol)
- **Action**: Enter "CCO" and predict
- **Elements to show**: Low risk banner, mostly green cards

### 10. Toxic Molecule Example
- **Filename**: `10_toxic_molecule.png`
- **Description**: Results for a toxic molecule (Benzene)
- **Action**: Enter "c1ccccc1" and predict
- **Elements to show**: High risk banner, red cards

## Capture Instructions

1. **Browser**: Use Chrome or Firefox
2. **Window Size**: 1920x1080 or similar widescreen
3. **DevTools**: Press F12, then Ctrl+Shift+P, type "screenshot"
4. **Format**: PNG format, full page or viewport
5. **Naming**: Use exact filenames listed above

## Quick Capture Commands

### Using Chrome DevTools:
1. Open DevTools (F12)
2. Press Ctrl+Shift+P
3. Type "Capture full size screenshot" or "Capture screenshot"
4. Save with the appropriate filename

### Using Windows Snipping Tool:
1. Press Win+Shift+S
2. Select the area to capture
3. Save to `assets/screenshots/` folder

## Post-Processing

After capturing:
1. Verify all screenshots are clear and readable
2. Ensure no sensitive information is visible
3. Optionally add annotations or highlights
4. Update this file with ✅ when each screenshot is captured

## Checklist

- [ ] 01_main_interface.png
- [ ] 02_model_info.png
- [ ] 03_results_chart.png
- [ ] 04_results_grid.png
- [ ] 05_demo_intro.png
- [ ] 06_demo_typing.png
- [ ] 07_demo_results.png
- [ ] 08_history.png
- [ ] 09_safe_molecule.png
- [ ] 10_toxic_molecule.png

