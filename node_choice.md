# NAV Classification: Key Differentiating Factors & Node Selection Logic

## Overview

This document explains **what makes NAV classifications different** and **why certain fields (nodes) appear in some branches but not others** in the classification trees.

Based on comprehensive analysis of 4 NAV classes (NAV_3, NAV_15, NAV_23, NAV_31), this guide details the hierarchical decision-making logic used in automated patient routing.

---

## Table of Contents

1. [Primary Classification Drivers](#primary-classification-drivers)
2. [Secondary Classification Factors](#secondary-classification-factors)
3. [Tertiary Factors (Within-Class Refinement)](#tertiary-factors-within-class-refinement)
4. [Why Fields Vary Across Branches](#why-fields-vary-across-branches)
5. [Hierarchical Classification Logic](#hierarchical-classification-logic)
6. [Clinical Decision Matrix](#clinical-decision-matrix)
7. [Summary: Top 5 Classification Drivers](#summary-top-5-classification-drivers)

---

## PRIMARY CLASSIFICATION DRIVERS (Most Important)

### 1. BIOMARKER TRIPLE (ER/PR/HER2) - THE MOST CRITICAL FACTOR

**This is the #1 driver of classification**

| Class | ER Status | PR Status | HER2 Status | Clinical Name |
|-------|-----------|-----------|-------------|---------------|
| **NAV_3** | 100% **Negative** | 86% Negative | 100% **Negative** | **Triple-Negative (TNBC)** |
| **NAV_15** | **Mixed** (55% Pos, 45% Neg) | **Mixed** | **Mixed** | **Heterogeneous profiles** |
| **NAV_23** | 100% **Positive** | 100% **Positive** | 100% **Negative** | **Luminal A/B (Hormone+)** |
| **NAV_31** | 80% Positive | 60% Positive | Rarely tested | **Predominantly DCIS** |

**Why this matters:**

- **Different treatment pathways**:
  - ER+/PR+ → Hormone therapy (Tamoxifen, Aromatase Inhibitors)
  - HER2+ → Targeted therapy (Trastuzumab, Pertuzumab)
  - Triple-negative → Chemotherapy only (no targeted options)
- **Different prognosis**: Hormone+ has better long-term outcomes
- **Different biology**: Each subtype has distinct molecular mechanisms

---

### 2. STAGE (Disease Extent) - SECOND MOST CRITICAL

| Class | Stage Distribution | Significance |
|-------|-------------------|--------------|
| **NAV_3** | IA (46%), IB (31%), IIA (23%) | **Early invasive** |
| **NAV_15** | Mixed stages | **Heterogeneous** |
| **NAV_23** | IA (dominant), IIA (some) | **Early invasive** |
| **NAV_31** | **Stage 0 (70%)**, IA (20%), I (10%) | **Predominantly non-invasive DCIS** |

**Why this matters:**

- **Stage 0 (DCIS)** vs **Invasive** is fundamentally different:
  - **DCIS** = Non-invasive, confined to ducts, >95% cure rate
  - **Invasive** = Has spread to breast tissue, can metastasize
- **Treatment intensity** scales with stage
- **Prognosis** dramatically different

---

### 3. HISTOLOGY (Tumor Type)

| Class | Histology | Why It Matters |
|-------|-----------|----------------|
| **NAV_3** | 100% **Invasive Ductal Carcinoma (IDC)** | Invasive, aggressive |
| **NAV_15** | Mixed (IDC dominant) | Variable |
| **NAV_23** | 100% **Invasive Ductal Carcinoma (IDC)** | Invasive, moderate |
| **NAV_31** | **70% DCIS**, 30% IDC | **Non-invasive** (pre-cancer) |

**Critical distinction:**

- **DCIS** (Ductal Carcinoma In Situ) = Stage 0, not yet invasive, pre-cancerous
- **IDC** (Invasive Ductal Carcinoma) = Has invaded surrounding tissue, can spread
- **ILC** (Invasive Lobular Carcinoma) = Different growth pattern, harder to detect

---

## SECONDARY CLASSIFICATION FACTORS

### 4. GERMLINE GENETICS (BRCA1/2)

| Class | BRCA Status | Treatment Impact |
|-------|-------------|------------------|
| **NAV_3** | 100% **BRCA Negative** | Sporadic TNBC, no PARP inhibitors |
| **NAV_15** | Mixed/Variable | Some hereditary cases |
| **NAV_23** | Not defining | Not tested routinely |
| **NAV_31** | 71% tested, mixed | Variable |

**Why this matters:**

- **BRCA+ patients** → Eligible for PARP inhibitors (Olaparib), different surveillance, genetic counseling for family
- **BRCA- patients** → Sporadic cancer, standard treatment protocols
- **Treatment choice**: BRCA+ TNBC patients can use PARP inhibitors instead of/in addition to chemotherapy

---

### 5. LATERALITY (Left/Right/Bilateral)

| Class | Laterality | Uniqueness |
|-------|------------|------------|
| **NAV_3** | 100% **Right breast** | **Highly unusual - classification-defining** |
| **NAV_15** | Mixed | Variable |
| **NAV_23** | Mixed (Left/Right/Bilateral all represented) | Variable |
| **NAV_31** | 60% Left, 20% Right, 20% Bilateral | Variable |

**Why NAV_3's right-sided pattern matters:**

- 100% right-sided is **statistically unusual** (normally 50/50 distribution)
- Suggests a **specific patient subgroup** or cohort effect
- May indicate shared environmental/genetic factors
- **Bilateral disease (20% in NAV_31)** requires careful assessment and different surgical approach

---

### 6. LYMPHOVASCULAR INVASION (LVI)

| Class | LVI Status | Prognostic Impact |
|-------|------------|-------------------|
| **NAV_3** | 100% **Absent** | Favorable despite TNBC |
| **NAV_15** | Variable | Variable |
| **NAV_23** | Variable (assessed by pathway) | Affects radiation/chemo decisions |
| **NAV_31** | N/A (DCIS doesn't invade) | Not applicable for non-invasive disease |

**Why this matters:**

- **LVI present** → Cancer cells in blood/lymph vessels → Higher metastatic risk → More aggressive treatment
- **LVI absent** → Better prognosis → May avoid some treatments
- **Affects radiation field planning** and **adjuvant chemotherapy decisions**

---

### 7. GRADE (Tumor Differentiation)

| Class | Grade Distribution | Aggressiveness |
|-------|-------------------|----------------|
| **NAV_3** | Grade II (60%), Grade III (40%) | Moderate to high |
| **NAV_15** | Mixed | Variable |
| **NAV_23** | Grade II (dominant), Grade III (some) | Low to moderate |
| **NAV_31** | Grade II (60%), Grade III (20%) | Moderate (for DCIS) |

**Grading system:**

- **Grade I** → Well-differentiated, slow-growing, better prognosis
- **Grade II** → Moderately differentiated, intermediate behavior
- **Grade III** → Poorly differentiated, aggressive, worse prognosis

**Why this matters:**

- Grade + Stage determine **baseline risk assessment**
- Grade III tumors need more intensive treatment
- Used in combination with biomarkers for treatment planning

---

### 8. TREATMENT STATUS

| Class | Treatment Status | Phase |
|-------|------------------|-------|
| **NAV_3** | Active/Completed | Variable (active treatment cohort) |
| **NAV_15** | Variable | Variable |
| **NAV_23** | Active/Completed | Variable |
| **NAV_31** | **100% Completed** | **Post-treatment surveillance** |

**Why this matters:**

- **NAV_31** represents **follow-up cohort**, not active treatment
- Different data collection needs:
  - Active treatment → Treatment planning, toxicity monitoring
  - Completed treatment → Surveillance, recurrence detection
- Affects which fields are relevant (e.g., chemotherapy details vs. follow-up imaging)

---

## TERTIARY FACTORS (Within-Class Refinement)

### 9. DCIS Component Present

**Appears as major branching point in NAV_23 tree (Left G2 IA DCIS+ vs DCIS-)**

**Impact:**

- **DCIS+** (invasive cancer with DCIS component):
  - Affects **margin requirements** (need wider clear margins)
  - Affects **recurrence risk** (higher with extensive DCIS)
  - Requires **MRBS scoring** (histologic complexity assessment)
  - May require **re-excision** if margins inadequate

- **DCIS-** (pure invasive cancer):
  - Simpler histology
  - Standard margin requirements
  - MRBS score less critical (grade alone sufficient)

---

### 10. Oncotype DX Score (Genomic Testing)

**Critical for NAV_23 (ER+/PR+/HER2-) - TREATMENT DRIVER**

| Oncotype Score | Risk Category | Chemotherapy Recommendation | Endocrine Therapy |
|----------------|---------------|----------------------------|-------------------|
| **0-25** | **Low** | Not recommended | Yes (5-10 years) |
| **26-30** | **Intermediate** | Consider (discuss with patient) | Yes (5-10 years) |
| **31+** | **High** | Strongly recommended | Yes (after chemo) |

**Why Oncotype appears in NAV_23 but not NAV_3:**

- **NAV_23** (ER+/PR+/HER2-): Oncotype DX is **THE decision tool** for chemo vs. endocrine only
- **NAV_3** (Triple-negative): Always gets chemotherapy regardless of genomic testing
- **Other subtypes**: Use different tests (MammaPrint, EndoPredict, etc.)

---

### 11. Ki67 (Proliferation Index)

**Appears prominently in ER+ pathways (NAV_23)**

**Ki67 thresholds:**

- **Low (<20%)** → Luminal A subtype → Less aggressive → Endocrine therapy may suffice
- **High (≥20%)** → Luminal B subtype → More aggressive → May need chemotherapy

**Why Ki67 appears in some branches but not others:**

- **NAV_23 DCIS+ paths**: Ki67 helps predict recurrence risk and need for chemotherapy
- **NAV_23 DCIS- paths**: May still use Ki67 but less critical (Oncotype DX provides similar info)
- **NAV_3 (TNBC)**: Ki67 not treatment-determining (always high, always gets chemo)
- **NAV_31 (DCIS)**: Ki67 occasionally used but not standard for pure DCIS

---

### 12. MRBS Score (Modified Bloom-Richardson Score / Nottingham Histologic Score)

**Components of MRBS:**

1. **Tubule formation** (1-3 points)
2. **Nuclear pleomorphism** (1-3 points)
3. **Mitotic count** (1-3 points)

**Total score:**
- 3-5 points = Grade I
- 6-7 points = Grade II
- 8-9 points = Grade III

**When MRBS appears vs. when it doesn't:**

✅ **MRBS PRESENT:**
- **DCIS+ cases** (Left G2 IA DCIS+ in NAV_23): Tumor heterogeneity requires detailed histologic grading
- **High grade + advanced stage** (Left G3 IIIC): Complete prognostic profile needed
- **Complex histology**: Multiple foci, mixed differentiation

❌ **MRBS ABSENT:**
- **DCIS- cases** (pure invasive): Grade alone provides sufficient prognostic information
- **Low-risk profiles** (Right G2 IA DCIS-): Oncotype DX will provide genomic assessment anyway
- **Simplified pathways**: When grade + biomarkers + stage provide enough information

**Clinical reasoning:**

- DCIS component increases complexity → Need MRBS for detailed assessment
- Pure invasive disease is more homogeneous → Grade (II or III) is sufficient
- Cost/time efficiency: Don't run tests that don't change management

---

### 13. Lymph Node Status

**Critical staging component:**

- **N0** (Node-negative) → Better prognosis, less treatment
- **N1** (1-3 positive nodes) → Requires chemotherapy + radiation
- **N1a** (Micrometastases or 1-3 nodes) → Intermediate risk
- **N3a** (10+ positive nodes) → Advanced disease, aggressive treatment

**Example from NAV_23:**

- **Left G2 IA**: Sentinel node negative (N0) → May avoid chemotherapy if Oncotype low
- **Left G2 IIA**: 2/11 nodes positive (N1a) → Chemotherapy + radiation required
- **Left G3 IIIC**: 14+ nodes positive (N3a) → Extensive nodal involvement → Neoadjuvant chemotherapy + mastectomy

---

## WHY FIELDS VARY ACROSS BRANCHES

### Understanding Node Selection Logic

**The tree structure follows a fundamental principle:**

> **Each node (field) appears ONLY when it influences treatment decisions in that specific clinical context.**

---

### Case Study: NAV_23 Left G2 IA - DCIS+ vs DCIS-

#### Path 1: DCIS+ (Lines 80-103 in nav_23_branching_tree.md)

```
L_G2_IA_DCIS_T (DCIS Present = True)
  → ER Status → ER IHC %
  → PR Status → PR IHC %
  → HER2 Status → HER2 IHC → HER2 FISH
  → Ki67 %                           ← PRESENT
  → MRBS Score                       ← PRESENT
  → TNM Staging
  → Tumor Size/Location
  → Margins → LVI Status             ← EXPLICIT
  → Lymph Nodes
  → Germline Testing
  → Oncotype DX Risk
```

#### Path 2: DCIS- (Lines 106-127)

```
L_G2_IA_DCIS_F (DCIS Present = False)
  → ER Status → ER IHC %
  → PR Status → PR IHC %
  → HER2 Status → HER2 IHC → HER2 FISH
  → Ki67 %                           ← PRESENT
  → TNM Staging                      ← MRBS MISSING!
  → Tumor Size/Location
  → Margins                          ← LVI less prominent
  → Lymph Nodes
  → Germline Testing
  → Oncotype DX Risk
```

---

### Field-by-Field Reasoning

#### 1. MRBS Score (Nottingham Histologic Score)

**✅ Appears in DCIS+ but not DCIS-**

**DCIS+ cases need MRBS because:**
- DCIS component increases **tumor heterogeneity**
- MRBS evaluates: Tubule formation + Nuclear pleomorphism + Mitotic count
- When DCIS is present, the **histologic complexity** requires detailed grading
- Affects surgical planning (wider margins needed for DCIS)
- Helps assess **recurrence risk** (high MRBS + DCIS = higher risk)

**DCIS- cases skip MRBS because:**
- Pure invasive disease without DCIS is more **homogeneous**
- Grade alone (II or III) provides sufficient prognostic information
- **Oncotype DX score** will provide comprehensive genomic risk assessment
- Less critical for treatment decision when no DCIS component
- **Cost/efficiency**: Don't run tests that don't change management

---

#### 2. Ki67 % (Proliferation Marker)

**✅ Appears consistently in both DCIS+ and DCIS- paths**

**Why it appears:**
- Ki67 is a **proliferation marker** critical for ER+/PR+/HER2- cancers
- Helps predict response to **endocrine therapy**
- Part of modern breast cancer assessment regardless of DCIS status
- Influences chemotherapy decisions alongside Oncotype DX
- Distinguishes **Luminal A** (<20% Ki67) from **Luminal B** (≥20% Ki67)

**Why universal:**
- Standard of care for all hormone-positive breast cancer
- Inexpensive, routinely performed on all specimens
- Complements Oncotype DX (when available)

---

#### 3. LVI (Lymphovascular Invasion)

**✅ Explicitly listed in DCIS+ paths, less prominent in DCIS-**

**Why more prominent in DCIS+ paths:**
- DCIS+ tumors have **higher risk of LVI** (transition from in situ to invasive)
- LVI status affects:
  - **Radiation field planning** (larger field if LVI+)
  - **Need for adjuvant chemotherapy** (LVI+ increases systemic recurrence risk)
  - **Recurrence risk assessment** (local and distant)
- When DCIS and invasive components coexist, LVI indicates **aggressive invasion pattern**

**Why less emphasized in DCIS-:**
- Still assessed, but less likely to be present in pure invasive G2 tumors
- Less complex histology = lower LVI risk in early stage
- Oncotype DX and node status provide similar prognostic information

---

#### 4. HER2 FISH

**✅ Appears in most pathways after HER2 IHC**

**When HER2 FISH is performed:**
- **HER2 IHC = 2+** (equivocal) → FISH required to confirm amplification
- **HER2 IHC = 0, 1+** (negative) → FISH NOT needed
- **HER2 IHC = 3+** (positive) → FISH NOT needed (already confirmed positive)

**Why it appears in the tree:**
- Completes HER2 assessment workflow
- Determines eligibility for **HER2-targeted therapy** (Trastuzumab, Pertuzumab)
- Critical treatment decision point

---

#### 5. Oncotype DX Risk Categories

**✅ Appears prominently in NAV_23 (ER+/PR+/HER2-)**

**Why three risk branches (Low/Intermediate/High):**

- **Low (0-25)**:
  - Treatment: **Endocrine therapy only** (Tamoxifen or AI × 5-10 years)
  - Chemo: **Not recommended** (no benefit demonstrated)
  - Labs: Minimal (baseline only)

- **Intermediate (26-30)**:
  - Treatment: **Consider chemotherapy** (discuss risk/benefit with patient)
  - Patient factors: Age, comorbidities, patient preference
  - Labs: CBC, LFT, RFT (if chemo given)

- **High (31+)**:
  - Treatment: **Chemotherapy strongly recommended**
  - Regimen: AC-T or TC (dose-dense preferred)
  - Labs: **CBC/LFT/RFT/EF** (cardiac assessment before anthracyclines)

**Why NOT in NAV_3:**
- Triple-negative patients **always receive chemotherapy** regardless of genomic score
- No genomic test changes treatment decision for TNBC
- Oncotype DX not validated for triple-negative disease

---

#### 6. Laboratory Tests (CBC/LFT/RFT/EF)

**Appears selectively based on treatment plan:**

**✅ Labs REQUIRED when:**
- **Chemotherapy planned** (any regimen):
  - CBC: Baseline blood counts, monitor for cytopenias
  - LFT: Check liver function (many chemo drugs hepatically cleared)
  - RFT: Check kidney function (dose adjustments if renal impairment)

- **Anthracyclines planned** (AC-T regimen):
  - **EF (Ejection Fraction)**: Baseline cardiac function (anthracyclines are cardiotoxic)
  - Serial EF monitoring during and after treatment

- **Advanced stage** (IIIC):
  - Complete metabolic panel
  - Tumor markers (CA 15-3, CEA)

**❌ Labs NOT required when:**
- **Endocrine therapy only** (Oncotype Low):
  - No routine labs needed
  - Surveillance mammograms sufficient

- **DCIS without chemotherapy**:
  - Minimal lab work (pre-surgical clearance only)

---

### Pattern Analysis Across NAV_23 Branches

#### Low-Risk Pathway (Right G2 IA DCIS-)

```
Minimal markers → Oncotype DX → Treatment decision
```

**Fields present:**
- Basic biomarkers (ER/PR/HER2)
- TNM staging
- Pathology (margins, nodes)
- Germline testing (BRCA)
- **Oncotype DX** → Determines everything

**Fields omitted:**
- MRBS (not needed, grade sufficient)
- Ki67 (Oncotype provides better risk assessment)
- LVI (low risk, node-negative)
- Labs (only if chemo indicated by Oncotype)

**Reasoning:**
- Saves time and cost
- Oncotype DX will provide comprehensive genomic assessment
- Streamlined pathway for favorable-risk patients

---

#### High-Risk Pathway (Left G3 IIIC DCIS+)

```
Complete marker panel (MRBS, Ki67, LVI, ENE) → Oncotype DX → Aggressive treatment
```

**Fields present:**
- **All biomarkers** (ER%, PR%, HER2 IHC + FISH)
- **Ki67** (proliferation)
- **MRBS** (histologic grade)
- **LVI** (lymphovascular invasion)
- **Extranodal extension** (ENE - nodes penetrated)
- **14+ positive nodes** (N3a)
- **Oncotype DX** (may still guide neoadjuvant vs adjuvant timing)
- **Full labs** (CBC/LFT/RFT/EF)

**Reasoning:**
- Stage IIIC already indicates **aggressive disease**
- Need detailed prognostic markers upfront
- MRBS, Ki67, LVI help refine **neoadjuvant vs adjuvant** approach
- Extensive nodal disease (N3a) requires comprehensive workup
- EF critical (will receive anthracyclines)

---

## HIERARCHICAL CLASSIFICATION LOGIC

### Entry-Level Classification (Assigns Patient to NAV Class)

```python
# Pseudocode for NAV class assignment

def assign_nav_class(patient):

    # NAV_3: Sporadic Triple-Negative, Right-sided, Early Stage
    if (patient.er == "negative" AND
        patient.her2 == "negative" AND
        patient.brca1 == "negative" AND
        patient.brca2 == "negative" AND
        patient.laterality == "right" AND
        patient.histology == "invasive_ductal_carcinoma" AND
        patient.lvi == "absent" AND
        patient.stage in ["IA", "IB", "IIA"]):
        return "NAV_3"

    # NAV_23: Hormone-Positive, HER2-Negative, Postmenopausal
    elif (patient.er == "positive" AND
          patient.pr == "positive" AND
          patient.her2 == "negative" AND
          patient.menopausal_status == "postmenopausal" AND
          patient.histology == "invasive_ductal_carcinoma" AND
          patient.stage in ["IA", "IIA", "IIIC"]):
        return "NAV_23"

    # NAV_31: Predominantly DCIS with Completed Treatment
    elif (patient.stage == "0" OR
          (patient.histology == "dcis" AND patient.dcis_percentage > 50) AND
          patient.treatment_status == "completed"):
        return "NAV_31"

    # NAV_15: Heterogeneous Molecular Profiles
    elif (patient.biomarker_profile == "mixed"):
        return "NAV_15"

    else:
        return "OTHER_NAV_CLASS"
```

---

### Within-Class Branching (NAV_23 Example)

```python
# Once assigned to NAV_23, patient branches by:

def nav_23_pathway(patient):

    # Level 1: Laterality
    laterality = patient.laterality  # Left, Right, or Bilateral

    # Level 2: Grade
    grade = patient.grade  # II or III

    # Level 3: Stage
    stage = patient.stage  # IA, IIA, or IIIC

    # Level 4: DCIS Present
    dcis_present = patient.dcis_component  # True or False

    # Level 5: Biomarker Chain
    if dcis_present == True:
        # DCIS+ pathway: Need MRBS, Ki67, LVI explicitly
        mrbs_score = calculate_mrbs(patient)
        ki67 = patient.ki67_percentage
        lvi_status = patient.lvi

        # Margins critical for DCIS
        if patient.margins != "negative":
            recommend_re_excision()

    else:
        # DCIS- pathway: Simpler assessment
        ki67 = patient.ki67_percentage  # Still check
        # MRBS omitted (grade sufficient)
        # LVI less critical

    # Level 6: TNM, Pathology, Nodes
    tnm = get_tnm_stage(patient)
    nodes = patient.lymph_node_status

    # Level 7: Oncotype DX (Treatment Driver)
    oncotype_score = patient.oncotype_dx_score

    if oncotype_score <= 25:
        # Low Risk
        treatment = "Endocrine therapy only (Tamoxifen or AI × 5-10 years)"
        labs_required = False

    elif 26 <= oncotype_score <= 30:
        # Intermediate Risk
        treatment = "Consider chemotherapy (discuss with patient)"
        labs_required = True  # If chemo chosen

    else:  # oncotype_score > 30
        # High Risk
        treatment = "Chemotherapy (AC-T or TC) + Endocrine therapy"
        labs_required = True

        # Additional labs for anthracyclines
        ef_required = True  # Cardiac function

        if grade == "III" and stage == "IIIC":
            # Very high risk
            approach = "Neoadjuvant chemotherapy → Surgery → Adjuvant endocrine"
        else:
            approach = "Surgery → Adjuvant chemotherapy → Endocrine"

    return {
        "pathway": f"{laterality}_{grade}_{stage}_DCIS{'+' if dcis_present else '-'}",
        "treatment": treatment,
        "labs": labs_required
    }
```

---

## CLINICAL DECISION MATRIX

### Treatment by NAV Class

| Class | Primary Treatment | Rationale | Key Decision Factors |
|-------|------------------|-----------|---------------------|
| **NAV_3 (TNBC)** | **Chemotherapy** (AC-T or TC) | No hormone/HER2 targets available | Grade, Stage, PR status (rare ER-/PR+) |
| **NAV_23 (Hormone+)** | **Endocrine therapy** ± Chemotherapy | Hormone receptors present | **Oncotype DX score** (main driver) |
| **NAV_31 (DCIS)** | **Surgery + Radiation** ± Hormone therapy | Non-invasive, rarely needs chemo | ER status, grade, extent of DCIS |
| **NAV_15 (Mixed)** | **Varies by biomarkers** | Each patient individualized | ER, PR, HER2 status → Pathway selection |

---

### Node Inclusion Criteria Table

| Field/Node | Appears When | Omitted When | Reasoning |
|------------|--------------|--------------|-----------|
| **MRBS Score** | DCIS+, High Grade, Advanced Stage | Pure invasive low-risk | Histologic complexity assessment |
| **Ki67 %** | ER+ tumors (NAV_23), Most pathways | Sometimes in DCIS-only | Proliferation marker, Luminal A/B distinction |
| **LVI** | DCIS+, Node+, High grade | Low-risk node-negative | Invasion pattern affects recurrence |
| **Extranodal Extension** | Stage IIIC (N3a) only | Early stage | Indicates aggressive nodal disease |
| **Oncotype DX** | ER+/PR+/HER2- early stage | TNBC, HER2+, DCIS | Chemo decision for hormone+ only |
| **Labs (CBC/LFT)** | Chemotherapy planned | Endocrine only | Pre-chemo assessment |
| **EF (Ejection Fraction)** | Anthracyclines planned | Non-anthracycline regimens | Cardiac toxicity monitoring |
| **HER2 FISH** | HER2 IHC = 2+ (equivocal) | HER2 IHC = 0/1+ or 3+ | Confirms HER2 amplification |
| **BRCA Testing** | TNBC, Age <50, Family history | Older hormone+ without FH | PARP inhibitor eligibility |

---

### Risk-Stratified Assessment Logic

```
┌─────────────────────────────────────────────────────────────┐
│                   PATIENT ASSESSMENT                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
        ┌───────────────────┴───────────────────┐
        │                                       │
    LOW RISK                              HIGH RISK
        │                                       │
        ↓                                       ↓
┌───────────────────┐                  ┌────────────────────┐
│ STREAMLINED PATH  │                  │ COMPREHENSIVE PATH │
│                   │                  │                    │
│ • Basic biomarkers│                  │ • Full biomarkers  │
│ • Grade alone     │                  │ • MRBS score       │
│ • TNM staging     │                  │ • Ki67             │
│ • Oncotype DX     │                  │ • LVI/ENE          │
│ • Minimal labs    │                  │ • Oncotype DX      │
│                   │                  │ • Complete labs    │
└───────────────────┘                  └────────────────────┘
        │                                       │
        ↓                                       ↓
    ENDOCRINE                           CHEMOTHERAPY +
     THERAPY                              ENDOCRINE
```

---

## SUMMARY: Top 5 Classification Drivers

### 1. **ER/PR/HER2 Status** (Biomarker Triple)

**Determines treatment category**

- **ER+/PR+/HER2-** → Hormone therapy ± chemo (based on Oncotype)
- **ER-/PR-/HER2-** → Chemotherapy (no targeted options)
- **HER2+** (any ER/PR) → HER2-targeted therapy + chemo
- **Mixed** → Individualized based on dominant receptor

**Why #1:**
- Fundamentally changes treatment mechanism
- Determines which drugs will work
- Cannot be modified (intrinsic tumor biology)

---

### 2. **Stage** (T/N/M - Disease Extent)

**Determines treatment intensity**

- **Stage 0 (DCIS)** → Surgery ± radiation ± hormone (rarely chemo)
- **Stage I** → Surgery → adjuvant therapy (selective chemo)
- **Stage II** → Surgery → adjuvant chemo + radiation
- **Stage III** → Neoadjuvant chemo → surgery → adjuvant therapy
- **Stage IV** → Systemic therapy (palliative intent)

**Why #2:**
- Directly correlates with survival
- Determines surgical approach
- Influences chemotherapy intensity

---

### 3. **Histology** (Invasive vs. Non-invasive)

**Determines disease category**

- **DCIS** → Non-invasive, cannot metastasize, >95% cure
- **IDC** → Invasive, can spread, needs systemic therapy
- **ILC** → Invasive, different growth pattern, needs imaging-based monitoring

**Why #3:**
- DCIS vs. invasive is fundamentally different biology
- Treatment paradigm completely different
- Prognosis dramatically different

---

### 4. **BRCA Status** (Hereditary vs. Sporadic)

**Determines targeted therapy and family implications**

- **BRCA1/2 Positive** → PARP inhibitors (Olaparib), prophylactic surgery, family testing
- **BRCA1/2 Negative** → Standard treatment, sporadic cancer

**Why #4:**
- Opens new treatment options (PARP inhibitors for TNBC)
- Affects family members (50% inheritance risk)
- Influences surgical decisions (bilateral mastectomy consideration)

---

### 5. **Grade + Laterality + LVI** (Combined Risk Factors)

**Refines risk within class**

- **Grade III** → More aggressive, needs intensive treatment
- **LVI present** → Higher metastatic risk, more aggressive therapy
- **Bilateral** → Different surgical approach, suggests higher risk

**Why #5:**
- Fine-tunes treatment intensity
- Influences chemotherapy regimen choice
- Affects radiation planning

---

## WITHIN-CLASS BRANCHING LOGIC

### For NAV_23 (Hormone-Positive Breast Cancer)

**Primary decision tree:**

```
NAV_23 Entry → Laterality → Grade → Stage → DCIS Present → Oncotype DX → Treatment
```

**Treatment drivers:**

1. **Oncotype DX Score** (Most important for chemo decision)
   - Low → Endocrine only
   - Intermediate → Consider chemo
   - High → Chemo required

2. **Lymph Node Status**
   - N0 → May avoid chemo if Oncotype low
   - N+ → Usually requires chemo regardless

3. **DCIS Component**
   - DCIS+ → Need MRBS, wider margins, assess LVI
   - DCIS- → Simpler assessment

---

### For NAV_3 (Triple-Negative Breast Cancer)

**Primary decision tree:**

```
NAV_3 Entry → PR Status → Grade → Stage → DCIS Present → Treatment
```

**Treatment drivers:**

1. **Stage** (Most important - all get chemo, question is regimen)
   - Stage IA → TC × 4 (less intensive)
   - Stage IIA/IIB → AC-T × 8 (dose-dense)
   - Stage III → Neoadjuvant chemotherapy

2. **Grade**
   - Grade II → Standard regimen
   - Grade III → Aggressive regimen, consider immunotherapy

3. **PR Status** (Rare ER-/PR+ cases)
   - PR+ → May benefit from endocrine therapy
   - PR- → Pure triple-negative, chemo only

---

### For NAV_31 (DCIS - Stage 0)

**Primary decision tree:**

```
NAV_31 Entry → Histology (DCIS vs IDC) → Stage → Laterality → ER Status → Treatment
```

**Treatment drivers:**

1. **Histology**
   - Pure DCIS → Surgery + radiation ± hormone
   - DCIS + invasive → Treat as invasive

2. **ER Status**
   - ER+ → Add hormone therapy (Tamoxifen × 5 years)
   - ER- → Surgery + radiation only

3. **Extent of DCIS**
   - Limited → Lumpectomy + radiation
   - Extensive → Mastectomy consideration

---

## FUNDAMENTAL TRUTH

### **Classifications exist because treatment is different**

If two patients would receive the same treatment, they don't need different classifications.

**Example:**

- **NAV_3** (TNBC, right, early stage, BRCA-)
  - Treatment: AC-T × 8 cycles → Surgery → Radiation

- **NAV_23** (ER+/PR+/HER2-, Oncotype Low)
  - Treatment: Surgery → Radiation → Tamoxifen × 5-10 years

- **NAV_31** (DCIS, ER+)
  - Treatment: Lumpectomy → Radiation → Tamoxifen × 5 years

**These require different decision trees because treatment is fundamentally different.**

---

## KEY INSIGHTS FOR TREE CONSTRUCTION

### Design Principles

1. **Risk-Appropriate Testing**
   - Don't over-test low-risk patients (cost, time, unnecessary procedures)
   - Comprehensive workup for high-risk patients (guide aggressive treatment)

2. **Clinically Relevant Branching**
   - Each decision point must **change management**
   - If a factor doesn't affect treatment → don't branch on it

3. **Treatment-Focused Endpoints**
   - Every path leads to specific treatment recommendation
   - Clear, actionable endpoints

4. **Oncotype DX as Final Integrator** (for hormone+ disease)
   - Genomic test provides personalized chemo decision
   - Integrates all pathology factors into single score

5. **Efficiency**
   - High-risk paths get comprehensive workup
   - Low-risk paths get streamlined assessment
   - Minimizes unnecessary testing

---

## CONCLUSION

**The variation in fields (nodes) across branches is not random - it reflects evidence-based clinical practice where certain markers only matter in specific clinical contexts.**

**Key takeaway:**

> **Each node appears ONLY when it influences treatment decisions in that specific pathway. If a test doesn't change management, it doesn't appear in the tree.**

This ensures:
- ✅ **Efficient care** (no unnecessary testing)
- ✅ **Cost-effective** (targeted use of expensive tests)
- ✅ **Evidence-based** (follows clinical guidelines)
- ✅ **Patient-centered** (minimizes procedures, maximizes relevant information)

---

## Quick Reference: NAV Class Comparison Table

| Feature | NAV_3 | NAV_15 | NAV_23 | NAV_31 |
|---------|-------|--------|--------|--------|
| **Primary Characteristic** | Triple-Negative | Heterogeneous | Hormone+ | DCIS |
| **ER Status** | 100% Negative | Mixed | 100% Positive | 80% Positive |
| **PR Status** | 86% Negative | Mixed | 100% Positive | 60% Positive |
| **HER2 Status** | 100% Negative | Mixed | 100% Negative | Rarely tested |
| **Stage** | IA/IB/IIA | Mixed | IA/IIA/IIIC | 70% Stage 0 |
| **Histology** | 100% IDC | Mixed IDC | 100% IDC | 70% DCIS |
| **Laterality** | 100% Right | Mixed | Mixed | 60% Left |
| **BRCA Status** | 100% Negative | Mixed | Not defining | Mixed |
| **LVI** | 100% Absent | Variable | Variable | N/A |
| **Primary Treatment** | Chemotherapy | Variable | Endocrine ± Chemo | Surgery ± Hormone |
| **Treatment Driver** | Stage, Grade | Biomarkers | **Oncotype DX** | ER status |
| **Patients** | 5 | 9 | 9 | 7 |
| **Unique Fields** | 346 | 400 | 106 | 223 |
| **Pathway Complexity** | 120 pathways | High | 108 pathways | 504 pathways |

---

## Version History

- **v1.0** (2025-10-30): Initial comprehensive classification differentiation analysis
  - Analyzed 4 NAV classes (NAV_3, NAV_15, NAV_23, NAV_31)
  - Documented primary, secondary, and tertiary classification factors
  - Explained node selection logic with clinical reasoning
  - Created treatment decision matrices
  - Established hierarchical classification logic

---

## Contact & Support

For questions about NAV classification logic:
- Review this document for general principles
- Check individual class README files for class-specific details
- Examine branching tree markdown files for complete pathways
- Run verification scripts to confirm coverage

**Related Documents:**
- `class_content/nav_3/README.md` - Triple-Negative class
- `class_content/nav_15/README.md` - Heterogeneous class
- `class_content/nav_23/README.md` - Hormone-positive class
- `class_content/nav_31/README.md` - DCIS class
- Individual branching tree files for complete decision logic
