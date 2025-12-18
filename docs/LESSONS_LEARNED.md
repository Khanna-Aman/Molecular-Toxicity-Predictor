# Lessons Learned

Key insights and takeaways from building The Pocket Toxicologist.

---

## Technical Lessons

### 1. Graph Neural Networks

**What Worked:**
- PyTorch Geometric made GNN implementation straightforward
- 3-layer GCN was sufficient for this task (no need for GAT complexity)
- BatchNorm between GCN layers improved training stability
- Global mean pooling worked better than sum pooling for this dataset

**What Didn't Work:**
- Initial attempts without BatchNorm had unstable training
- Deeper networks (5+ layers) showed no improvement
- Edge features had minimal impact on performance

**Key Insight:**
> Simple architectures with proper normalization beat complex architectures with poor training dynamics.

### 2. Multi-Label Classification

**What Worked:**
- MaskedBCELoss for handling missing labels (-1 values)
- Class weighting based on positive ratios
- Using AUC as primary metric (not accuracy)

**What Didn't Work:**
- Standard BCE loss crashed on -1 labels
- Treating -1 as negative hurt model performance
- Matthews Correlation Coefficient (MCC) was noisy

**Key Insight:**
> The Tox21 dataset has ~60% missing labels. Proper masking was essential.

### 3. API Design

**What Worked:**
- Pydantic schemas caught bugs at serialization boundary
- FastAPI's automatic OpenAPI docs were invaluable
- Returning `is_valid=False` instead of 4xx errors simplified frontend logic

**What Didn't Work:**
- Initial design returned 400 for invalid SMILES (caused unnecessary error handling)
- Synchronous model loading caused slow startup

**Key Insight:**
> Design APIs for the client's convenience, not the server's convenience.

### 4. Frontend Development

**What Worked:**
- Scientific dark theme felt professional and domain-appropriate
- Monospace font (Fira Code) for SMILES was intuitive for chemists
- Left-border color coding for toxicity was immediately clear

**What Didn't Work:**
- Initial light theme felt "generic" and unprofessional
- WebDriver automation was unreliable for demos

**Key Insight:**
> Visual polish matters more than features for portfolio projects.

---

## Process Lessons

### 1. LLM Consultation Framework

**What Worked:**
- 3-way consultation (Augment → Claude → Gemini) provided diverse perspectives
- Writing own assessment FIRST prevented anchoring bias
- Saved consultations served as decision documentation

**What Didn't Work:**
- Sometimes got conflicting advice (had to use judgment)
- Over-consulting slowed momentum

**Key Insight:**
> Consult for major decisions, not every minor choice. Trust your judgment for implementation details.

### 2. MVP-First Development

**What Worked:**
- Building end-to-end MVP early surfaced integration issues
- Working system maintained motivation
- Could demo progress at any point

**What Didn't Work:**
- Initial temptation to "perfect the model first" wasted time
- Some technical debt accumulated (acceptable for MVP)

**Key Insight:**
> A working system with 70% accuracy is more valuable than a notebook with 80% accuracy.

### 3. Testing Strategy

**What Worked:**
- Writing tests after implementation was efficient for this project
- Fixture-based testing (conftest.py) reduced duplication
- Testing edge cases caught real bugs

**What Didn't Work:**
- TDD would have been overkill for rapid prototyping
- 100% coverage wasn't worth the effort for MVP

**Key Insight:**
> Test critical paths thoroughly. Accept lower coverage for non-critical code.

---

## Domain Lessons (Cheminformatics)

### 1. SMILES Handling

**What Worked:**
- RDKit canonicalization ensured consistent representations
- Salt removal (keep largest fragment) improved predictions
- Validating SMILES before processing prevented crashes

**Learned:**
- Empty SMILES (`""`) is valid in some contexts (RDKit returns empty mol)
- Some SMILES have multiple valid canonical forms
- Charge neutralization can change molecular properties

### 2. Molecular Features

**What Worked:**
- One-hot encoding for categorical features (atom type, hybridization)
- Including aromaticity and ring membership was important
- 39-dimensional atom features were sufficient

**Learned:**
- Too many features can hurt generalization
- Bond features mattered less than atom features for this task
- Hydrogen count was surprisingly informative

### 3. Dataset Characteristics

**What Worked:**
- Scaffold split prevented optimistic leakage
- Class weighting addressed imbalance
- Understanding task semantics (NR = Nuclear Receptor, SR = Stress Response)

**Learned:**
- Some tasks (NR-PPAR-gamma) are inherently harder
- ~60% of labels are missing (crucial for loss function design)
- Some compounds appear toxic for all endpoints (likely data artifacts)

---

## Quotes from LLM Consultations

> *"A beautiful app with 69% accuracy is more impressive than a broken CLI script with 85% accuracy."* — Gemini 3 (UI consultation)

> *"Recruiters spend ~30 seconds scanning a repo. Put a GIF at the top of README."* — Gemini 3 (documentation advice)

> *"Mitigation of hallucinations: Cross-verifying outputs between models drastically reduces the risk of adopting plausible-sounding but scientifically inaccurate solutions."* — Gemini 3 (on multi-LLM consultation)

---

## Summary: Top 5 Lessons

1. **Ship early, iterate often** — Working MVP beats perfect prototype
2. **Visual polish matters** — Professional UI creates professional impressions
3. **Simple architectures work** — 3-layer GCN beat complex alternatives
4. **Test critical paths** — 102 tests caught real bugs
5. **Seek diverse perspectives** — LLM consultation improved decisions

