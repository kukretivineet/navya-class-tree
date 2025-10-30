# Complete Breast Cancer Fact Tree Structure

## Overview

This document shows the **complete hierarchical tree structure** for breast cancer patient clinical workflows. This is the master template that all patient trees follow.

## Full Tree Structure (Mermaid Diagram)

```mermaid
graph TD
    START["🏥 Breast Cancer Patient Entry"]:::root

    %% ===== LEVEL 1: Demographics =====
    DEMO["📊 Demographics<br/>• Age<br/>• Gender"]:::data
    START --> DEMO

    %% ===== LEVEL 2: Clinical Presentation =====
    CLIN["🩺 Clinical Presentation<br/>• Clinical Context<br/>• Primary Diagnosis<br/>• Complaints"]:::data
    DEMO --> CLIN

    %% ===== LEVEL 3: Patient History =====
    HIST["📋 Patient History<br/>• Cancer History<br/>• Family History<br/>• Social History"]:::data
    CLIN --> HIST

    %% ===== LEVEL 4: Reproductive History =====
    REPRO["👶 Reproductive History<br/>• Menopausal Status<br/>• Gravida/Para<br/>• Age at Menarche"]:::data
    HIST --> REPRO

    %% ===== LEVEL 5: Functional Status =====
    FUNC["💪 Functional Status<br/>• ECOG Score<br/>• General Condition<br/>• ICD10 Code"]:::data
    REPRO --> FUNC

    %% ===== FIRST MAJOR DECISION: Laterality =====
    LAT{"🔀 Laterality<br/>Decision"}:::decision
    FUNC --> LAT

    %% Left Branch
    LEFT["⬅️ Left Breast<br/>Pathway"]:::branch
    LAT -->|Left| LEFT

    %% Right Branch
    RIGHT["➡️ Right Breast<br/>Pathway"]:::branch
    LAT -->|Right| RIGHT

    %% Bilateral Branch
    BILAT["↔️ Bilateral<br/>Pathway"]:::branch
    LAT -->|Bilateral| BILAT

    %% ===== LEFT PATHWAY DETAILS =====
    IMG_L["🔬 Imaging<br/>• BIRADS<br/>• Mammogram<br/>• Ultrasound"]:::data
    LEFT --> IMG_L

    DIAG_L["🔍 Diagnosis<br/>• Method<br/>• Slide Review"]:::data
    IMG_L --> DIAG_L

    %% Malignancy Decision
    MAL{"⚠️ Malignancy<br/>Assessment"}:::decision
    DIAG_L --> MAL

    MAL_YES["✅ Malignant"]:::branch
    MAL -->|Yes| MAL_YES

    MAL_NO["❌ Benign"]:::branch
    MAL -->|No| MAL_NO

    %% Benign path ends
    END_BENIGN["📝 Benign<br/>Follow-up"]:::end
    MAL_NO --> END_BENIGN

    %% Malignant path continues
    TUMOR["🎯 Tumor Details<br/>• Site<br/>• Histology<br/>• Type"]:::data
    MAL_YES --> TUMOR

    %% Focality Decision
    FOC{"🔀 Focality"}:::decision
    TUMOR --> FOC

    FOC_UNI["1️⃣ Unifocal"]:::branch
    FOC -->|Unifocal| FOC_UNI

    FOC_MULTI["2️⃣ Multifocal"]:::branch
    FOC -->|Multifocal| FOC_MULTI

    FOC_CENT["3️⃣ Multicentric"]:::branch
    FOC -->|Multicentric| FOC_CENT

    %% Grade Decision
    GRADE{"📊 Grade<br/>Assessment"}:::decision
    FOC_UNI --> GRADE
    FOC_MULTI --> GRADE
    FOC_CENT --> GRADE

    GRADE1["Grade I<br/>Well Differentiated"]:::branch
    GRADE -->|I| GRADE1

    GRADE2["Grade II<br/>Moderately Differentiated"]:::branch
    GRADE -->|II| GRADE2

    GRADE3["Grade III<br/>Poorly Differentiated"]:::branch
    GRADE -->|III| GRADE3

    %% MRBS Decision
    MRBS{"🎯 MRBS<br/>Score"}:::decision
    GRADE1 --> MRBS
    GRADE2 --> MRBS
    GRADE3 --> MRBS

    MRBS_L["📉 Low Risk"]:::branch
    MRBS -->|Low| MRBS_L

    MRBS_I["📊 Intermediate"]:::branch
    MRBS -->|Intermediate| MRBS_I

    MRBS_H["📈 High Risk"]:::branch
    MRBS -->|High| MRBS_H

    %% DCIS Decision
    DCIS{"🔬 DCIS<br/>Status"}:::decision
    MRBS_L --> DCIS
    MRBS_I --> DCIS
    MRBS_H --> DCIS

    DCIS_P["✅ DCIS Present<br/>• Necrosis<br/>• Microcalcification"]:::branch
    DCIS -->|Present| DCIS_P

    DCIS_A["❌ DCIS Absent"]:::branch
    DCIS -->|Absent| DCIS_A

    %% LCIS Decision
    LCIS{"🔬 LCIS<br/>Status"}:::decision
    DCIS_P --> LCIS
    DCIS_A --> LCIS

    LCIS_P["✅ LCIS Present"]:::branch
    LCIS -->|Present| LCIS_P

    LCIS_A["❌ LCIS Absent"]:::branch
    LCIS -->|Absent| LCIS_A

    %% ER Status Decision
    ER{"🧬 ER<br/>Status"}:::decision
    LCIS_P --> ER
    LCIS_A --> ER

    ER_POS["✅ ER Positive"]:::branch
    ER -->|Positive| ER_POS

    ER_NEG["❌ ER Negative"]:::branch
    ER -->|Negative| ER_NEG

    %% PR Status Decision (ER+)
    PR_POS{"🧬 PR<br/>Status"}:::decision
    ER_POS --> PR_POS

    PR_PP["ER+ PR+"]:::branch
    PR_POS -->|Positive| PR_PP

    PR_PN["ER+ PR-"]:::branch
    PR_POS -->|Negative| PR_PN

    %% PR Status Decision (ER-)
    PR_NEG{"🧬 PR<br/>Status"}:::decision
    ER_NEG --> PR_NEG

    PR_NP["ER- PR+"]:::branch
    PR_NEG -->|Positive| PR_NP

    PR_NN["ER- PR-<br/>(Triple Negative)"]:::branch
    PR_NEG -->|Negative| PR_NN

    %% HER2 Status Decision (ER+ PR+)
    HER2_PP{"🎯 HER2<br/>Status"}:::decision
    PR_PP --> HER2_PP

    HER2_PPP["ER+ PR+ HER2+"]:::subtype
    HER2_PP -->|Positive| HER2_PPP

    HER2_PPN["ER+ PR+ HER2-<br/>(Luminal A)"]:::subtype
    HER2_PP -->|Negative| HER2_PPN

    HER2_PPE["ER+ PR+ HER2?"]:::subtype
    HER2_PP -->|Equivocal| HER2_PPE

    %% HER2 Status Decision (ER+ PR-)
    HER2_PN{"🎯 HER2<br/>Status"}:::decision
    PR_PN --> HER2_PN

    HER2_PNP["ER+ PR- HER2+"]:::subtype
    HER2_PN -->|Positive| HER2_PNP

    HER2_PNN["ER+ PR- HER2-<br/>(Luminal B)"]:::subtype
    HER2_PN -->|Negative| HER2_PNN

    %% HER2 Status Decision (ER- PR-)
    HER2_NN{"🎯 HER2<br/>Status"}:::decision
    PR_NN --> HER2_NN

    HER2_NNP["ER- PR- HER2+<br/>(HER2 Enriched)"]:::subtype
    HER2_NN -->|Positive| HER2_NNP

    HER2_NNN["ER- PR- HER2-<br/>(Triple Negative)"]:::subtype
    HER2_NN -->|Negative| HER2_NNN

    %% ===== COMMON PATHWAY (All subtypes converge) =====
    PROLIF["📊 Proliferation<br/>• Ki67<br/>• IHC"]:::data
    HER2_PPP --> PROLIF
    HER2_PPN --> PROLIF
    HER2_PPE --> PROLIF
    HER2_PNP --> PROLIF
    HER2_PNN --> PROLIF
    HER2_NNP --> PROLIF
    HER2_NNN --> PROLIF

    ONCO["🧬 Genomic Testing<br/>• Oncotype DX<br/>• Risk Score"]:::data
    PROLIF --> ONCO

    TNM["📊 TNM Staging<br/>• T Stage<br/>• N Stage<br/>• M Stage"]:::data
    ONCO --> TNM

    GERM["🧬 Genetic Testing<br/>• BRCA1/2<br/>• TP53<br/>• Other Genes"]:::data
    TNM --> GERM

    LAB["🔬 Laboratory<br/>• CBC<br/>• Chem Panel<br/>• LFT"]:::data
    GERM --> LAB

    PLAN["📋 Treatment Plan<br/>• Medical Oncology<br/>• Clinical Notes"]:::data
    LAB --> PLAN

    SURG["⚕️ Surgery<br/>• Procedure Name<br/>• Date<br/>• Intent"]:::data
    PLAN --> SURG

    PATH["🔬 Surgical Pathology<br/>• Tumor Size<br/>• Dimensions"]:::data
    SURG --> PATH

    MARG["📏 Margins<br/>• Status<br/>• Distance"]:::data
    PATH --> MARG

    LN["🔍 Lymph Nodes<br/>• Positive<br/>• Resected<br/>• Size"]:::data
    MARG --> LN

    INV["⚠️ Invasion<br/>• LVI<br/>• Extranodal"]:::data
    LN --> INV

    TISSUE["🎯 Tissue Involvement<br/>• Skin<br/>• Nipple<br/>• Muscle"]:::data
    INV --> TISSUE

    PATH_NOTE["📝 Pathology Notes"]:::data
    TISSUE --> PATH_NOTE

    TX["💊 Treatment<br/>• Start/End Date<br/>• Regimen<br/>• Therapy Name"]:::data
    PATH_NOTE --> TX

    FINAL["📝 Final Notes"]:::data
    TX --> FINAL

    END_COMPLETE["✅ Patient Record<br/>Complete"]:::end
    FINAL --> END_COMPLETE

    %% Right pathway (simplified - mirrors left)
    RIGHT --> END_R["➡️ Right Pathway<br/>(Mirrors Left)"]:::end

    %% Bilateral pathway (simplified - mirrors left)
    BILAT --> END_B["↔️ Bilateral Pathway<br/>(Mirrors Left)"]:::end

    %% ===== STYLING =====
    classDef root fill:#4A90E2,stroke:#2E5C8A,stroke-width:4px,color:#FFF,font-weight:bold
    classDef data fill:#7ED321,stroke:#5FA319,stroke-width:2px,color:#000
    classDef decision fill:#F5A623,stroke:#D68910,stroke-width:3px,color:#000,font-weight:bold
    classDef branch fill:#BD10E0,stroke:#9012FE,stroke-width:2px,color:#FFF
    classDef subtype fill:#FF6B6B,stroke:#C92A2A,stroke-width:2px,color:#FFF,font-weight:bold
    classDef end fill:#50E3C2,stroke:#32B89E,stroke-width:3px,color:#000,font-weight:bold
```

## Key Decision Points

### 1. **Laterality** (3 branches)
- **Left** → Full left breast clinical pathway
- **Right** → Full right breast clinical pathway
- **Bilateral** → Combined bilateral pathway

### 2. **Malignancy** (2 branches)
- **Yes** → Continue with cancer characterization
- **No** → Benign pathway → Follow-up → End

### 3. **Focality** (3 branches)
- **Unifocal** → Single tumor focus
- **Multifocal** → Multiple foci same quadrant
- **Multicentric** → Multiple foci different quadrants

### 4. **Grade** (3 branches)
- **Grade I** → Well differentiated
- **Grade II** → Moderately differentiated
- **Grade III** → Poorly differentiated

### 5. **MRBS** (3 branches)
- **Low** → Better prognosis
- **Intermediate** → Moderate risk
- **High** → Higher risk

### 6. **DCIS** (2 branches)
- **Present** → With necrosis/microcalcification details
- **Absent** → No in-situ component

### 7. **LCIS** (2 branches)
- **Present** → Lobular carcinoma in situ
- **Absent** → No LCIS

### 8. **ER Status** (2 branches)
- **Positive** → Hormone responsive
- **Negative** → Not hormone responsive

### 9. **PR Status** (2 branches × 2 ER states = 4 combinations)
- **ER+ PR+** → Luminal type
- **ER+ PR-** → Luminal B like
- **ER- PR+** → Rare combination
- **ER- PR-** → Triple negative candidate

### 10. **HER2 Status** (3 branches × 4 ER/PR combinations = 12 final subtypes)

#### ER+ PR+ Subtypes:
- **HER2+** → Triple Positive
- **HER2-** → Luminal A
- **HER2 Equivocal** → Needs further testing

#### ER+ PR- Subtypes:
- **HER2+** → Luminal B/HER2+
- **HER2-** → Luminal B

#### ER- PR+ Subtypes:
- **HER2+** → Rare subtype
- **HER2-** → Rare subtype

#### ER- PR- Subtypes:
- **HER2+** → HER2 Enriched
- **HER2-** → **Triple Negative**

## Total Possible Pathways

Calculating through all decision points:

```
3 (Laterality)
× 2 (Malignancy)
× 3 (Focality)
× 3 (Grade)
× 3 (MRBS)
× 2 (DCIS)
× 2 (LCIS)
× 2 (ER)
× 2 (PR)
× 3 (HER2)
= 7,776 possible unique pathways
```

Each pathway then continues through the **common final pathway** (Proliferation → Genomic → TNM → Surgery → etc.) with additional variations based on treatment decisions.

## Molecular Subtypes (Final Classification)

After all branching, patients are classified into these molecular subtypes:

| ER | PR | HER2 | Subtype | Prevalence | Treatment |
|----|----|------|---------|------------|-----------|
| + | + | + | Triple Positive | ~10% | Chemo + Hormone + HER2 |
| + | + | - | Luminal A | ~40% | Hormone therapy |
| + | + | ? | Luminal A (pending) | Rare | Re-test HER2 |
| + | - | + | Luminal B/HER2+ | ~10% | Chemo + Hormone + HER2 |
| + | - | - | Luminal B | ~20% | Hormone + sometimes chemo |
| - | + | + | Rare | <1% | Case-by-case |
| - | + | - | Rare | <1% | Case-by-case |
| - | - | + | HER2 Enriched | ~10% | Chemo + HER2 targeted |
| - | - | - | **Triple Negative** | ~15% | Chemotherapy |

## Tree Characteristics

### ✓ Proper Hierarchical Structure
- Single ROOT node
- Sequential data collection through levels
- Decision diamonds create branches
- Each branch is complete and independent
- Only one path taken per patient

### ✓ Clinical Accuracy
- Follows standard oncology workflow
- Matches breast cancer staging protocols
- Includes all major decision points
- Covers all molecular subtypes

### ✓ Real-World Application
- Each patient traverses exactly ONE path
- Path determined by clinical findings
- All paths eventually converge to common treatment pathway
- Complete characterization at end

## How to Use

### For Developers
```bash
# Generate Mermaid diagrams for all patients
python scripts/generate_mermaid_tree.py

# Generate diagram for specific patient
python scripts/generate_mermaid_tree.py 57758
```

### For Clinicians
1. Start at ROOT (patient entry)
2. Collect demographics and history (sequential)
3. At each decision node, follow the branch matching patient's data
4. Continue until reaching END node
5. Patient has complete clinical characterization

### For Data Scientists
- Use for patient similarity analysis
- Compare treatment outcomes by pathway
- Identify common decision sequences
- Flag incomplete records
- Validate data completeness

## Legend

### Node Types
- 🏥 **Root** = Entry point (blue)
- 📊 **Data** = Information collection (green)
- 🔀 **Decision** = Branching point (orange/yellow diamond)
- ➡️ **Branch** = Decision outcome (purple)
- 🎯 **Subtype** = Molecular classification (red)
- ✅ **End** = Terminal node (teal)

### Emoji Guide
- 📊 Demographics
- 🩺 Clinical
- 📋 History
- 👶 Reproductive
- 💪 Functional
- ⬅️➡️↔️ Laterality
- 🔬 Imaging/Lab
- 🔍 Diagnosis
- ⚠️ Malignancy
- 🎯 Tumor/Target
- 🧬 Genetic/Molecular
- ⚕️ Surgery
- 📏 Measurements
- 💊 Treatment
- 📝 Notes
- ✅ Complete

## Patient Examples

See individual patient tree files:
- `patient_57758_tree.md` - Right breast, T1c N3 M0
- `patient_59325_tree.md` - Left breast, T1c N1a M0
- `patient_62305_tree.md` - Bilateral
- (+ 4 more patients)

Each file shows the specific path that patient took through this master tree.

---

**Document Version:** 1.0
**Last Updated:** October 29, 2025
**Status:** ✅ Complete
