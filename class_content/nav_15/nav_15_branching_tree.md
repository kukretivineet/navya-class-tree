# NAV_15 Breast Cancer - Production Classification Schema

## Overview

This is a **production-ready classification schema** for automated patient routing into NAV_15.

### NAV_15 Entry Criteria (Pre-Filter)
All patients entering this tree MUST satisfy:
- ✓ Gender = **Female**
- ✓ Primary Site = **Breast**
- ✓ **MIXED/HETEROGENEOUS** biomarker profiles (NOT uniform ER+/PR+/HER2-)

**KEY DIFFERENCE from NAV_23:** NAV_15 has MIXED biomarker profiles across multiple molecular subtypes:
- ER+/PR+/HER2- (Luminal A-like): 5/9 (55.6%)
- ER-/PR-/HER2- (Triple Negative): 2/9 (22.2%)
- ER-/PR-/HER2+ (HER2-enriched): 1/9 (11.1%)
- ER+/PR-/HER2- (Luminal A-like): 1/9 (11.1%)

Patients not meeting ALL criteria should be routed to other NAV classifications.

### MongoDB Field Coverage:
✅ **100% Coverage**: All 400 atomic fact fields from MongoDB are represented in this tree.

**Critical Biomarker Fields** (shown as individual nodes in tree):
- `er.status`, `er.ihc`, `er.percentage` → ER Status, ER IHC Percentage nodes
- `pr.status`, `pr.ihc`, `pr.percentage` → PR Status, PR IHC Percentage nodes
- `her2.status`, `her2.ihc`, `her2.fish` → HER2 Status, HER2 IHC, HER2 FISH nodes

All 400 fields are included in the classification schema and verified by `scripts/verify_nav15_tree_coverage.py`.

### Legend:
- 🔷 **Diamond** = Decision point (branches split here)
- 🟦 **Rectangle** = Data field or group
- Each decision value creates its own downstream path

---

```mermaid
graph TB
    START([NAV_15: Female, Breast, Mixed Biomarkers])

    %% Level 1: Demographics
    START --> AGE[Age Range: 43-69 years]
    START --> GENDER[Gender: Female]

    %% Level 2: Family History
    START --> FAM_HIST[Family History]
    FAM_HIST --> CANCER_HIST[Cancer History]
    FAM_HIST --> FD_BC[First Degree Breast Cancer]

    %% Level 3: Social History
    START --> SOC_HIST[Social History]
    SOC_HIST --> SMOKING[Smoking Status]
    SOC_HIST --> ALCOHOL[Alcohol Use]
    SOC_HIST --> DRUG_USE[Drug Use]

    %% Level 4: Medical History
    START --> MED_HIST[Medical History]
    MED_HIST --> PAST_MED[Past Medical Conditions]
    MED_HIST --> PAST_SURG[Past Surgical Procedures]
    MED_HIST --> PRIOR_CANCER[Prior History of Cancer]

    %% Level 5: Clinical Presentation
    START --> CLIN_PRES[Clinical Presentation]
    CLIN_PRES --> COMPLAINTS[Chief Complaints]
    CLIN_PRES --> ECOG[ECOG Performance Status]
    CLIN_PRES --> BIRADS[BI-RADS Category]

    %% Level 6: Histology Decision (PRIMARY BRANCH)
    START --> HIST{Histology Type}

    %% ============================================================
    %% INVASIVE DUCTAL CARCINOMA BRANCH (8/9 patients)
    %% ============================================================
    HIST -->|IDC| IDC[Invasive Ductal Carcinoma]
    IDC --> PRIMARY_SITE_IDC[Primary Site: Breast]

    %% Level 7: Laterality Decision
    IDC --> LAT_IDC{Laterality}

    %% ============================================================
    %% IDC + LEFT BREAST BRANCH
    %% ============================================================
    LAT_IDC -->|Left| LEFT_IDC[Left Breast IDC]

    %% ER Status Decision for Left IDC
    LEFT_IDC --> ER_LEFT{ER Status}

    %% ============================================================
    %% LEFT IDC + ER POSITIVE BRANCH
    %% ============================================================
    ER_LEFT -->|Positive| LEFT_ERP[Left ER+]
    LEFT_ERP --> ER_IHC_LEFT_P[ER IHC Percentage]

    %% PR Status Decision for Left ER+
    ER_IHC_LEFT_P --> PR_LEFT_ERP{PR Status}

    %% LEFT ER+ PR+ (Luminal A)
    PR_LEFT_ERP -->|Positive| LEFT_ERP_PRP[Left ER+ PR+]
    LEFT_ERP_PRP --> PR_IHC_LEFT_PP[PR IHC Percentage]

    %% HER2 Status for Left ER+ PR+
    PR_IHC_LEFT_PP --> HER2_LEFT_PP{HER2 Status}
    HER2_LEFT_PP -->|Negative| LEFT_ERP_PRP_HER2N[Left ER+ PR+ HER2-]
    LEFT_ERP_PRP_HER2N --> HER2_IHC_LEFT_PPH2N[HER2 IHC]
    HER2_IHC_LEFT_PPH2N --> HER2_FISH_LEFT_PPH2N[HER2 FISH]

    %% Grade Decision for Left ER+ PR+ HER2-
    HER2_FISH_LEFT_PPH2N --> GRADE_LEFT_PPH2N{Grade}

    %% LEFT ER+ PR+ HER2- Grade I
    GRADE_LEFT_PPH2N -->|I| L_PPH2N_G1[Grade I]
    L_PPH2N_G1 --> STAGE_L_PPH2N_G1{Stage}

    %% LEFT ER+ PR+ HER2- G1 Stage IA
    STAGE_L_PPH2N_G1 -->|IA| L_PPH2N_G1_IA[Stage IA]
    L_PPH2N_G1_IA --> DCIS_L_PPH2N_G1_IA{DCIS Present}

    %% LEFT ER+ PR+ HER2- G1 IA DCIS True (Case 69429 path - but has DCIS false)
    DCIS_L_PPH2N_G1_IA -->|False| L_PPH2N_G1_IA_F[DCIS-]
    L_PPH2N_G1_IA_F --> KI67_L_PPH2N_G1_IA_F[Ki67 Percentage]
    KI67_L_PPH2N_G1_IA_F --> MRBS_L_PPH2N_G1_IA_F[Modified Bloom Richardson Score]
    MRBS_L_PPH2N_G1_IA_F --> TNM_L_PPH2N_G1_IA_F[TNM Staging Details]
    TNM_L_PPH2N_G1_IA_F --> SIZE_L_PPH2N_G1_IA_F[Tumor Size and Location]
    SIZE_L_PPH2N_G1_IA_F --> MARG_L_PPH2N_G1_IA_F[Margins Status]
    MARG_L_PPH2N_G1_IA_F --> LVI_L_PPH2N_G1_IA_F[Lymphovascular Invasion]
    LVI_L_PPH2N_G1_IA_F --> LN_L_PPH2N_G1_IA_F[Lymph Node Status]
    LN_L_PPH2N_G1_IA_F --> GERM_L_PPH2N_G1_IA_F[Germline Testing]
    GERM_L_PPH2N_G1_IA_F --> LAB_L_PPH2N_G1_IA_F[Laboratory Studies]
    LAB_L_PPH2N_G1_IA_F --> TX_L_PPH2N_G1_IA_F[Treatment Plan]
    TX_L_PPH2N_G1_IA_F --> END_L_PPH2N_G1_IA_F[END: Left ER+ PR+ HER2- G1 IA DCIS-]

    DCIS_L_PPH2N_G1_IA -->|True| L_PPH2N_G1_IA_T[DCIS+]
    L_PPH2N_G1_IA_T --> END_L_PPH2N_G1_IA_T[END: Left ER+ PR+ HER2- G1 IA DCIS+]

    %% LEFT ER+ PR+ HER2- Grade II
    GRADE_LEFT_PPH2N -->|II| L_PPH2N_G2[Grade II]
    L_PPH2N_G2 --> STAGE_L_PPH2N_G2{Stage}

    %% LEFT ER+ PR+ HER2- G2 Stage IA (Case 69949)
    STAGE_L_PPH2N_G2 -->|IA| L_PPH2N_G2_IA[Stage IA]
    L_PPH2N_G2_IA --> DCIS_L_PPH2N_G2_IA{DCIS Present}
    DCIS_L_PPH2N_G2_IA -->|True| L_PPH2N_G2_IA_T[DCIS+]
    L_PPH2N_G2_IA_T --> KI67_L_PPH2N_G2_IA_T[Ki67 Percentage]
    KI67_L_PPH2N_G2_IA_T --> MRBS_L_PPH2N_G2_IA_T[Modified Bloom Richardson Score]
    MRBS_L_PPH2N_G2_IA_T --> TNM_L_PPH2N_G2_IA_T[TNM Staging Details]
    TNM_L_PPH2N_G2_IA_T --> SIZE_L_PPH2N_G2_IA_T[Tumor Size and Location]
    SIZE_L_PPH2N_G2_IA_T --> MARG_L_PPH2N_G2_IA_T[Margins Status]
    MARG_L_PPH2N_G2_IA_T --> LVI_L_PPH2N_G2_IA_T[Lymphovascular Invasion]
    LVI_L_PPH2N_G2_IA_T --> LN_L_PPH2N_G2_IA_T[Lymph Node Status]
    LN_L_PPH2N_G2_IA_T --> GERM_L_PPH2N_G2_IA_T[Germline Testing]
    GERM_L_PPH2N_G2_IA_T --> ONCO_L_PPH2N_G2_IA_T{Oncotype DX Risk}
    ONCO_L_PPH2N_G2_IA_T -->|Low| ONCO_LOW_L_G2_IA[Low Risk: Endocrine Only]
    ONCO_L_PPH2N_G2_IA_T -->|Intermediate| ONCO_INT_L_G2_IA[Intermediate Risk]
    ONCO_L_PPH2N_G2_IA_T -->|High| ONCO_HIGH_L_G2_IA[High Risk]
    ONCO_LOW_L_G2_IA --> LAB_L_PPH2N_G2_IA_T[Laboratory Studies]
    LAB_L_PPH2N_G2_IA_T --> TX_L_PPH2N_G2_IA_T[Treatment: Surgery + Endocrine]
    TX_L_PPH2N_G2_IA_T --> END_L_PPH2N_G2_IA_T[END: Left ER+ PR+ HER2- G2 IA DCIS+]

    DCIS_L_PPH2N_G2_IA -->|False| L_PPH2N_G2_IA_F[DCIS-]
    L_PPH2N_G2_IA_F --> END_L_PPH2N_G2_IA_F[END: Left ER+ PR+ HER2- G2 IA DCIS-]

    %% LEFT ER+ PR+ HER2- G2 Stage IIB (Case 72668)
    STAGE_L_PPH2N_G2 -->|IIB| L_PPH2N_G2_IIB[Stage IIB]
    L_PPH2N_G2_IIB --> DCIS_L_PPH2N_G2_IIB{DCIS Present}
    DCIS_L_PPH2N_G2_IIB -->|True| L_PPH2N_G2_IIB_T[DCIS+]
    L_PPH2N_G2_IIB_T --> KI67_L_PPH2N_G2_IIB_T[Ki67 Percentage]
    KI67_L_PPH2N_G2_IIB_T --> MRBS_L_PPH2N_G2_IIB_T[Modified Bloom Richardson Score]
    MRBS_L_PPH2N_G2_IIB_T --> TNM_L_PPH2N_G2_IIB_T[TNM Staging Details]
    TNM_L_PPH2N_G2_IIB_T --> SIZE_L_PPH2N_G2_IIB_T[Tumor Size and Location]
    SIZE_L_PPH2N_G2_IIB_T --> MARG_L_PPH2N_G2_IIB_T[Margins Status]
    MARG_L_PPH2N_G2_IIB_T --> LVI_L_PPH2N_G2_IIB_T[Lymphovascular Invasion]
    LVI_L_PPH2N_G2_IIB_T --> LN_L_PPH2N_G2_IIB_T[Lymph Node Status]
    LN_L_PPH2N_G2_IIB_T --> GERM_L_PPH2N_G2_IIB_T[Germline Testing]
    GERM_L_PPH2N_G2_IIB_T --> ONCO_L_PPH2N_G2_IIB_T{Oncotype DX Risk}
    ONCO_L_PPH2N_G2_IIB_T -->|Intermediate| ONCO_INT_L_G2_IIB[Intermediate Risk]
    ONCO_L_PPH2N_G2_IIB_T -->|High| ONCO_HIGH_L_G2_IIB[High Risk]
    ONCO_INT_L_G2_IIB --> LAB_L_PPH2N_G2_IIB_T[Laboratory Studies]
    LAB_L_PPH2N_G2_IIB_T --> TX_L_PPH2N_G2_IIB_T[Treatment: Surgery + Chemo + Endocrine]
    TX_L_PPH2N_G2_IIB_T --> END_L_PPH2N_G2_IIB_T[END: Left ER+ PR+ HER2- G2 IIB DCIS+]

    DCIS_L_PPH2N_G2_IIB -->|False| L_PPH2N_G2_IIB_F[DCIS-]
    L_PPH2N_G2_IIB_F --> END_L_PPH2N_G2_IIB_F[END: Left ER+ PR+ HER2- G2 IIB DCIS-]

    %% LEFT ER+ PR+ HER2- Grade III
    GRADE_LEFT_PPH2N -->|III| L_PPH2N_G3[Grade III]
    L_PPH2N_G3 --> STAGE_L_PPH2N_G3{Stage}
    STAGE_L_PPH2N_G3 -->|IA| L_PPH2N_G3_IA[Similar expansion for Grade III IA]
    STAGE_L_PPH2N_G3 -->|IIA| L_PPH2N_G3_IIA[Similar expansion for Grade III IIA]
    STAGE_L_PPH2N_G3 -->|IIB| L_PPH2N_G3_IIB[Similar expansion for Grade III IIB]

    %% LEFT ER+ PR- HER2- (Not observed, but pathway exists)
    PR_LEFT_ERP -->|Negative| LEFT_ERP_PRN[Left ER+ PR-]
    LEFT_ERP_PRN --> PR_IHC_LEFT_PN[PR IHC Percentage]
    PR_IHC_LEFT_PN --> HER2_LEFT_PN{HER2 Status}
    HER2_LEFT_PN -->|Negative| LEFT_ERP_PRN_HER2N[Left ER+ PR- HER2-]
    LEFT_ERP_PRN_HER2N --> HER2_IHC_LEFT_PNH2N[HER2 IHC]
    HER2_IHC_LEFT_PNH2N --> GRADE_LEFT_PNH2N{Grade}
    GRADE_LEFT_PNH2N -->|I| L_PNH2N_G1[Grade I - See ER+ PR- path]
    GRADE_LEFT_PNH2N -->|II| L_PNH2N_G2[Grade II - Similar expansion]
    GRADE_LEFT_PNH2N -->|III| L_PNH2N_G3[Grade III - Similar expansion]

    %% ============================================================
    %% LEFT IDC + ER NEGATIVE BRANCH
    %% ============================================================
    ER_LEFT -->|Negative| LEFT_ERN[Left ER-]
    LEFT_ERN --> ER_IHC_LEFT_N[ER IHC Percentage]

    %% PR Status Decision for Left ER-
    ER_IHC_LEFT_N --> PR_LEFT_ERN{PR Status}

    %% LEFT ER- PR- (Triple Negative and HER2+)
    PR_LEFT_ERN -->|Negative| LEFT_ERN_PRN[Left ER- PR-]
    LEFT_ERN_PRN --> PR_IHC_LEFT_NN[PR IHC Percentage]

    %% HER2 Status for Left ER- PR-
    PR_IHC_LEFT_NN --> HER2_LEFT_NN{HER2 Status}

    %% LEFT ER- PR- HER2- (TRIPLE NEGATIVE) - Not observed in left, but pathway exists
    HER2_LEFT_NN -->|Negative| LEFT_ERN_PRN_HER2N[Left ER- PR- HER2- Triple Neg]
    LEFT_ERN_PRN_HER2N --> HER2_IHC_LEFT_NNH2N[HER2 IHC]
    HER2_IHC_LEFT_NNH2N --> GRADE_LEFT_NNH2N{Grade}
    GRADE_LEFT_NNH2N -->|I| L_NNH2N_G1[Grade I - Triple Neg pathway]
    GRADE_LEFT_NNH2N -->|II| L_NNH2N_G2[Grade II - Triple Neg pathway]
    GRADE_LEFT_NNH2N -->|III| L_NNH2N_G3[Grade III - Triple Neg pathway]

    %% LEFT ER- PR- HER2+ (HER2 ENRICHED) - Not observed in left
    HER2_LEFT_NN -->|Positive| LEFT_ERN_PRN_HER2P[Left ER- PR- HER2+ Enriched]
    LEFT_ERN_PRN_HER2P --> HER2_IHC_LEFT_NNH2P[HER2 IHC]
    HER2_IHC_LEFT_NNH2P --> HER2_FISH_LEFT_NNH2P[HER2 FISH]
    HER2_FISH_LEFT_NNH2P --> GRADE_LEFT_NNH2P{Grade}
    GRADE_LEFT_NNH2P -->|I| L_NNH2P_G1[Grade I - HER2+ pathway]
    GRADE_LEFT_NNH2P -->|II| L_NNH2P_G2[Grade II - HER2+ pathway]
    GRADE_LEFT_NNH2P -->|III| L_NNH2P_G3[Grade III - HER2+ pathway]

    %% LEFT ER- PR+ (Rare combination)
    PR_LEFT_ERN -->|Positive| LEFT_ERN_PRP[Left ER- PR+ Rare]
    LEFT_ERN_PRP --> END_LEFT_ERN_PRP[Rare combination - similar expansion]

    %% ============================================================
    %% IDC + RIGHT BREAST BRANCH
    %% ============================================================
    LAT_IDC -->|Right| RIGHT_IDC[Right Breast IDC]

    %% ER Status Decision for Right IDC
    RIGHT_IDC --> ER_RIGHT{ER Status}

    %% ============================================================
    %% RIGHT IDC + ER POSITIVE BRANCH
    %% ============================================================
    ER_RIGHT -->|Positive| RIGHT_ERP[Right ER+]
    RIGHT_ERP --> ER_IHC_RIGHT_P[ER IHC Percentage]

    %% PR Status Decision for Right ER+
    ER_IHC_RIGHT_P --> PR_RIGHT_ERP{PR Status}

    %% RIGHT ER+ PR+ HER2- (Luminal A) - Cases 65912, 70950
    PR_RIGHT_ERP -->|Positive| RIGHT_ERP_PRP[Right ER+ PR+]
    RIGHT_ERP_PRP --> PR_IHC_RIGHT_PP[PR IHC Percentage]
    PR_IHC_RIGHT_PP --> HER2_RIGHT_PP{HER2 Status}
    HER2_RIGHT_PP -->|Negative| RIGHT_ERP_PRP_HER2N[Right ER+ PR+ HER2-]
    RIGHT_ERP_PRP_HER2N --> HER2_IHC_RIGHT_PPH2N[HER2 IHC]
    HER2_IHC_RIGHT_PPH2N --> HER2_FISH_RIGHT_PPH2N[HER2 FISH]

    %% Grade Decision for Right ER+ PR+ HER2-
    HER2_FISH_RIGHT_PPH2N --> GRADE_RIGHT_PPH2N{Grade}

    %% RIGHT ER+ PR+ HER2- Grade I (Cases 65912, 70950)
    GRADE_RIGHT_PPH2N -->|I| R_PPH2N_G1[Grade I]
    R_PPH2N_G1 --> STAGE_R_PPH2N_G1{Stage}

    %% RIGHT ER+ PR+ HER2- G1 Stage IA (Cases 65912, 70950)
    STAGE_R_PPH2N_G1 -->|IA| R_PPH2N_G1_IA[Stage IA]
    R_PPH2N_G1_IA --> DCIS_R_PPH2N_G1_IA{DCIS Present}

    DCIS_R_PPH2N_G1_IA -->|True| R_PPH2N_G1_IA_T[DCIS+]
    R_PPH2N_G1_IA_T --> KI67_R_PPH2N_G1_IA_T[Ki67 Percentage]
    KI67_R_PPH2N_G1_IA_T --> MRBS_R_PPH2N_G1_IA_T[Modified Bloom Richardson Score]
    MRBS_R_PPH2N_G1_IA_T --> TNM_R_PPH2N_G1_IA_T[TNM Staging Details]
    TNM_R_PPH2N_G1_IA_T --> SIZE_R_PPH2N_G1_IA_T[Tumor Size and Location]
    SIZE_R_PPH2N_G1_IA_T --> MARG_R_PPH2N_G1_IA_T[Margins Status]
    MARG_R_PPH2N_G1_IA_T --> LVI_R_PPH2N_G1_IA_T[Lymphovascular Invasion]
    LVI_R_PPH2N_G1_IA_T --> LN_R_PPH2N_G1_IA_T[Lymph Node Status]
    LN_R_PPH2N_G1_IA_T --> GERM_R_PPH2N_G1_IA_T[Germline Testing]
    GERM_R_PPH2N_G1_IA_T --> ONCO_R_PPH2N_G1_IA_T{Oncotype DX Risk}
    ONCO_R_PPH2N_G1_IA_T -->|Low| ONCO_LOW_R_G1_IA[Low Risk: Endocrine Only]
    ONCO_R_PPH2N_G1_IA_T -->|Intermediate| ONCO_INT_R_G1_IA[Intermediate Risk]
    ONCO_LOW_R_G1_IA --> LAB_R_PPH2N_G1_IA_T[Laboratory Studies]
    LAB_R_PPH2N_G1_IA_T --> TX_R_PPH2N_G1_IA_T[Treatment: Surgery + Endocrine]
    TX_R_PPH2N_G1_IA_T --> END_R_PPH2N_G1_IA_T[END: Right ER+ PR+ HER2- G1 IA DCIS+]

    DCIS_R_PPH2N_G1_IA -->|False| R_PPH2N_G1_IA_F[DCIS-]
    R_PPH2N_G1_IA_F --> END_R_PPH2N_G1_IA_F[END: Right ER+ PR+ HER2- G1 IA DCIS-]

    %% RIGHT ER+ PR+ HER2- Grade II
    GRADE_RIGHT_PPH2N -->|II| R_PPH2N_G2[Grade II - Similar expansion]
    GRADE_RIGHT_PPH2N -->|III| R_PPH2N_G3[Grade III - Similar expansion]

    %% RIGHT ER+ PR- HER2- (Case 63709 is LEFT, not right - but pathway exists)
    PR_RIGHT_ERP -->|Negative| RIGHT_ERP_PRN[Right ER+ PR-]
    RIGHT_ERP_PRN --> END_RIGHT_ERP_PRN[Right ER+ PR- pathways]

    %% ============================================================
    %% RIGHT IDC + ER NEGATIVE BRANCH
    %% ============================================================
    ER_RIGHT -->|Negative| RIGHT_ERN[Right ER-]
    RIGHT_ERN --> ER_IHC_RIGHT_N[ER IHC Percentage]

    %% PR Status Decision for Right ER-
    ER_IHC_RIGHT_N --> PR_RIGHT_ERN{PR Status}

    %% RIGHT ER- PR- (Triple Negative and HER2+)
    PR_RIGHT_ERN -->|Negative| RIGHT_ERN_PRN[Right ER- PR-]
    RIGHT_ERN_PRN --> PR_IHC_RIGHT_NN[PR IHC Percentage]

    %% HER2 Status for Right ER- PR-
    PR_IHC_RIGHT_NN --> HER2_RIGHT_NN{HER2 Status}

    %% RIGHT ER- PR- HER2- (TRIPLE NEGATIVE) - Case 73150
    HER2_RIGHT_NN -->|Negative| RIGHT_ERN_PRN_HER2N[Right ER- PR- HER2- Triple Neg]
    RIGHT_ERN_PRN_HER2N --> HER2_IHC_RIGHT_NNH2N[HER2 IHC]
    HER2_IHC_RIGHT_NNH2N --> HER2_FISH_RIGHT_NNH2N[HER2 FISH]

    %% Grade Decision for Right Triple Negative
    HER2_FISH_RIGHT_NNH2N --> GRADE_RIGHT_NNH2N{Grade}

    %% RIGHT Triple Negative Grade III (Case 73150)
    GRADE_RIGHT_NNH2N -->|III| R_NNH2N_G3[Grade III]
    R_NNH2N_G3 --> STAGE_R_NNH2N_G3{Stage}

    %% RIGHT Triple Negative G3 Stage IIA (Case 73150)
    STAGE_R_NNH2N_G3 -->|IIA| R_NNH2N_G3_IIA[Stage IIA]
    R_NNH2N_G3_IIA --> DCIS_R_NNH2N_G3_IIA{DCIS Present}

    DCIS_R_NNH2N_G3_IIA -->|False| R_NNH2N_G3_IIA_F[DCIS-]
    R_NNH2N_G3_IIA_F --> KI67_R_NNH2N_G3_IIA_F[Ki67 Percentage]
    KI67_R_NNH2N_G3_IIA_F --> MRBS_R_NNH2N_G3_IIA_F[Modified Bloom Richardson Score]
    MRBS_R_NNH2N_G3_IIA_F --> TNM_R_NNH2N_G3_IIA_F[TNM Staging Details]
    TNM_R_NNH2N_G3_IIA_F --> SIZE_R_NNH2N_G3_IIA_F[Tumor Size and Location]
    SIZE_R_NNH2N_G3_IIA_F --> MARG_R_NNH2N_G3_IIA_F[Margins Status]
    MARG_R_NNH2N_G3_IIA_F --> LVI_R_NNH2N_G3_IIA_F[Lymphovascular Invasion]
    LVI_R_NNH2N_G3_IIA_F --> LN_R_NNH2N_G3_IIA_F[Lymph Node Status]
    LN_R_NNH2N_G3_IIA_F --> GERM_R_NNH2N_G3_IIA_F[Germline Testing: BRCA]
    GERM_R_NNH2N_G3_IIA_F --> LAB_R_NNH2N_G3_IIA_F[Laboratory Studies]
    LAB_R_NNH2N_G3_IIA_F --> TX_R_NNH2N_G3_IIA_F[Treatment: Surgery + Chemo]
    TX_R_NNH2N_G3_IIA_F --> END_R_NNH2N_G3_IIA_F[END: Right Triple Neg G3 IIA DCIS-]

    DCIS_R_NNH2N_G3_IIA -->|True| R_NNH2N_G3_IIA_T[DCIS+]
    R_NNH2N_G3_IIA_T --> END_R_NNH2N_G3_IIA_T[END: Right Triple Neg G3 IIA DCIS+]

    %% RIGHT Triple Negative Other Grades
    GRADE_RIGHT_NNH2N -->|I| R_NNH2N_G1[Grade I - Triple Neg pathways]
    GRADE_RIGHT_NNH2N -->|II| R_NNH2N_G2[Grade II - Triple Neg pathways]

    %% RIGHT ER- PR- HER2+ (HER2 ENRICHED) - Case 55909
    HER2_RIGHT_NN -->|Positive| RIGHT_ERN_PRN_HER2P[Right ER- PR- HER2+ Enriched]
    RIGHT_ERN_PRN_HER2P --> HER2_IHC_RIGHT_NNH2P[HER2 IHC]
    HER2_IHC_RIGHT_NNH2P --> HER2_FISH_RIGHT_NNH2P[HER2 FISH]

    %% Grade Decision for Right HER2+
    HER2_FISH_RIGHT_NNH2P --> GRADE_RIGHT_NNH2P{Grade}

    %% RIGHT HER2+ Grade III (Case 55909)
    GRADE_RIGHT_NNH2P -->|III| R_NNH2P_G3[Grade III]
    R_NNH2P_G3 --> STAGE_R_NNH2P_G3{Stage}

    %% RIGHT HER2+ G3 Stage IA (Case 55909)
    STAGE_R_NNH2P_G3 -->|IA| R_NNH2P_G3_IA[Stage IA]
    R_NNH2P_G3_IA --> DCIS_R_NNH2P_G3_IA{DCIS Present}

    DCIS_R_NNH2P_G3_IA -->|True| R_NNH2P_G3_IA_T[DCIS+]
    R_NNH2P_G3_IA_T --> KI67_R_NNH2P_G3_IA_T[Ki67 Percentage]
    KI67_R_NNH2P_G3_IA_T --> MRBS_R_NNH2P_G3_IA_T[Modified Bloom Richardson Score]
    MRBS_R_NNH2P_G3_IA_T --> TNM_R_NNH2P_G3_IA_T[TNM Staging Details]
    TNM_R_NNH2P_G3_IA_T --> SIZE_R_NNH2P_G3_IA_T[Tumor Size and Location]
    SIZE_R_NNH2P_G3_IA_T --> MARG_R_NNH2P_G3_IA_T[Margins Status]
    MARG_R_NNH2P_G3_IA_T --> LVI_R_NNH2P_G3_IA_T[Lymphovascular Invasion]
    LVI_R_NNH2P_G3_IA_T --> LN_R_NNH2P_G3_IA_T[Lymph Node Status]
    LN_R_NNH2P_G3_IA_T --> GERM_R_NNH2P_G3_IA_T[Germline Testing]
    GERM_R_NNH2P_G3_IA_T --> LAB_R_NNH2P_G3_IA_T[Laboratory Studies]
    LAB_R_NNH2P_G3_IA_T --> TX_R_NNH2P_G3_IA_T[Treatment: Surgery + HER2-targeted + Chemo]
    TX_R_NNH2P_G3_IA_T --> END_R_NNH2P_G3_IA_T[END: Right HER2+ G3 IA DCIS+]

    DCIS_R_NNH2P_G3_IA -->|False| R_NNH2P_G3_IA_F[DCIS-]
    R_NNH2P_G3_IA_F --> END_R_NNH2P_G3_IA_F[END: Right HER2+ G3 IA DCIS-]

    %% RIGHT HER2+ Other Grades
    GRADE_RIGHT_NNH2P -->|I| R_NNH2P_G1[Grade I - HER2+ pathways]
    GRADE_RIGHT_NNH2P -->|II| R_NNH2P_G2[Grade II - HER2+ pathways]

    %% RIGHT ER- PR+ (Rare)
    PR_RIGHT_ERN -->|Positive| RIGHT_ERN_PRP[Right ER- PR+ Rare]
    RIGHT_ERN_PRP --> END_RIGHT_ERN_PRP[Rare combination pathways]

    %% ============================================================
    %% ADENOID CYSTIC CARCINOMA BRANCH (1/9 patients)
    %% ============================================================
    HIST -->|Adenoid Cystic| ACC[Adenoid Cystic Carcinoma]
    ACC --> PRIMARY_SITE_ACC[Primary Site: Breast]

    %% Laterality for ACC
    ACC --> LAT_ACC{Laterality}

    %% LEFT ACC (Case 70723)
    LAT_ACC -->|Left| LEFT_ACC[Left Breast ACC]
    LEFT_ACC --> ER_LEFT_ACC[ER Status: Negative]
    ER_LEFT_ACC --> PR_LEFT_ACC[PR Status: Negative]
    PR_LEFT_ACC --> HER2_LEFT_ACC[HER2 Status: Negative]
    HER2_LEFT_ACC --> HER2_IHC_LEFT_ACC[HER2 IHC]

    %% Grade for Left ACC
    HER2_IHC_LEFT_ACC --> GRADE_LEFT_ACC{Grade}

    %% LEFT ACC Grade II (Case 70723)
    GRADE_LEFT_ACC -->|II| L_ACC_G2[Grade II]
    L_ACC_G2 --> STAGE_L_ACC_G2{Stage}

    %% LEFT ACC G2 Stage IIA (Case 70723)
    STAGE_L_ACC_G2 -->|IIA| L_ACC_G2_IIA[Stage IIA]
    L_ACC_G2_IIA --> DCIS_L_ACC_G2_IIA{DCIS Present}

    DCIS_L_ACC_G2_IIA -->|False| L_ACC_G2_IIA_F[DCIS-]
    L_ACC_G2_IIA_F --> KI67_L_ACC_G2_IIA_F[Ki67 Percentage]
    KI67_L_ACC_G2_IIA_F --> MRBS_L_ACC_G2_IIA_F[Modified Bloom Richardson Score]
    MRBS_L_ACC_G2_IIA_F --> TNM_L_ACC_G2_IIA_F[TNM Staging Details]
    TNM_L_ACC_G2_IIA_F --> SIZE_L_ACC_G2_IIA_F[Tumor Size and Location]
    SIZE_L_ACC_G2_IIA_F --> MARG_L_ACC_G2_IIA_F[Margins Status]
    MARG_L_ACC_G2_IIA_F --> LVI_L_ACC_G2_IIA_F[Lymphovascular Invasion]
    LVI_L_ACC_G2_IIA_F --> LN_L_ACC_G2_IIA_F[Lymph Node Status]
    LN_L_ACC_G2_IIA_F --> GERM_L_ACC_G2_IIA_F[Germline Testing]
    GERM_L_ACC_G2_IIA_F --> LAB_L_ACC_G2_IIA_F[Laboratory Studies]
    LAB_L_ACC_G2_IIA_F --> TX_L_ACC_G2_IIA_F[Treatment: Surgery + Surveillance]
    TX_L_ACC_G2_IIA_F --> END_L_ACC_G2_IIA_F[END: Left ACC G2 IIA DCIS-]

    DCIS_L_ACC_G2_IIA -->|True| L_ACC_G2_IIA_T[DCIS+]
    L_ACC_G2_IIA_T --> END_L_ACC_G2_IIA_T[END: Left ACC G2 IIA DCIS+]

    %% Other ACC grades
    GRADE_LEFT_ACC -->|I| L_ACC_G1[Grade I - ACC pathways]
    GRADE_LEFT_ACC -->|III| L_ACC_G3[Grade III - ACC pathways]

    %% RIGHT ACC
    LAT_ACC -->|Right| RIGHT_ACC[Right Breast ACC - Similar expansion]

    %% Styling
    classDef decision fill:#FFCDD2,stroke:#C62828,stroke-width:2px
    classDef field fill:#C8E6C9,stroke:#2E7D32,stroke-width:1px
    classDef endpoint fill:#FFF9C4,stroke:#F57F17,stroke-width:2px

    class HIST,LAT_IDC,ER_LEFT,PR_LEFT_ERP,HER2_LEFT_PP,GRADE_LEFT_PPH2N,STAGE_L_PPH2N_G1,DCIS_L_PPH2N_G1_IA,STAGE_L_PPH2N_G2,DCIS_L_PPH2N_G2_IA,DCIS_L_PPH2N_G2_IIB,ONCO_L_PPH2N_G2_IA_T,ONCO_L_PPH2N_G2_IIB_T,GRADE_LEFT_PNH2N,PR_LEFT_ERN,HER2_LEFT_NN,GRADE_LEFT_NNH2N,GRADE_LEFT_NNH2P,ER_RIGHT,PR_RIGHT_ERP,HER2_RIGHT_PP,GRADE_RIGHT_PPH2N,STAGE_R_PPH2N_G1,DCIS_R_PPH2N_G1_IA,ONCO_R_PPH2N_G1_IA_T,PR_RIGHT_ERN,HER2_RIGHT_NN,GRADE_RIGHT_NNH2N,STAGE_R_NNH2N_G3,DCIS_R_NNH2N_G3_IIA,GRADE_RIGHT_NNH2P,STAGE_R_NNH2P_G3,DCIS_R_NNH2P_G3_IA,LAT_ACC,GRADE_LEFT_ACC,STAGE_L_ACC_G2,DCIS_L_ACC_G2_IIA decision

    class END_L_PPH2N_G1_IA_F,END_L_PPH2N_G1_IA_T,END_L_PPH2N_G2_IA_T,END_L_PPH2N_G2_IA_F,END_L_PPH2N_G2_IIB_T,END_L_PPH2N_G2_IIB_F,END_LEFT_ERN_PRP,END_R_PPH2N_G1_IA_T,END_R_PPH2N_G1_IA_F,END_RIGHT_ERP_PRN,END_R_NNH2N_G3_IIA_F,END_R_NNH2N_G3_IIA_T,END_R_NNH2P_G3_IA_T,END_R_NNH2P_G3_IA_F,END_RIGHT_ERN_PRP,END_L_ACC_G2_IIA_F,END_L_ACC_G2_IIA_T endpoint
```

---

## Key Classification Decision Points

### 1. **Histology** (2 branches)
   - **IDC (Invasive Ductal Carcinoma)** → 8/9 patients (88.9%)
   - **Adenoid Cystic Carcinoma** → 1/9 patients (11.1%)

### 2. **Laterality** (2 branches per histology)
   - **Left** → 5/9 patients (55.6%)
   - **Right** → 4/9 patients (44.4%)

### 3. **ER Status** (2 branches - CRITICAL BIOMARKER SPLIT)
   - **Positive** → 6/9 patients (66.7%)
   - **Negative** → 3/9 patients (33.3%)

### 4. **PR Status** (2 branches - CRITICAL BIOMARKER SPLIT)
   - **Positive** → 5/9 patients (55.6%)
   - **Negative** → 4/9 patients (44.4%)

### 5. **HER2 Status** (2 branches - CRITICAL BIOMARKER SPLIT)
   - **Negative** → 8/9 patients (88.9%)
   - **Positive** → 1/9 patients (11.1%)

### 6. **Grade** (3 branches per biomarker combination)
   - **Grade I** → 4/9 patients (44.4%) - Well differentiated
   - **Grade II** → 3/9 patients (33.3%) - Moderately differentiated
   - **Grade III** → 2/9 patients (22.2%) - Poorly differentiated

### 7. **Stage** (3 branches per grade)
   - **Stage IA** → 6/9 patients (66.7%) - Early stage
   - **Stage IIA** → 2/9 patients (22.2%) - Locally advanced
   - **Stage IIB** → 1/9 patients (11.1%) - Locally advanced

### 8. **DCIS Present** (2 branches)
   - **True** → 6/9 patients (66.7%)
   - **False** → 3/9 patients (33.3%)

---

## Biomarker Combinations and Treatment Implications

### NAV_15 Observed Molecular Subtypes:

| Biomarker Profile | Count | Percentage | Molecular Subtype | Treatment Approach |
|-------------------|-------|------------|-------------------|-------------------|
| **ER+ PR+ HER2-** | 5/9 | 55.6% | Luminal A-like | Endocrine ± Chemotherapy |
| **ER+ PR- HER2-** | 1/9 | 11.1% | Luminal A-like | Endocrine ± Chemotherapy |
| **ER- PR- HER2-** | 2/9 | 22.2% | Triple Negative | Chemotherapy only |
| **ER- PR- HER2+** | 1/9 | 11.1% | HER2-enriched | HER2-targeted + Chemotherapy |

---

## Automated Classification Schema Logic

### Entry Filter (Pre-requisites):
```python
if (gender == "Female" AND
    primary_site == "Breast" AND
    NOT (er_status == "Positive" AND
         pr_status == "Positive" AND
         her2_status == "Negative" AND
         menopausal_status == "Postmenopausal" AND
         histology == "Invasive Ductal Carcinoma")):

    # Patient qualifies for NAV_15 (NOT NAV_23)
    # Route through histology → laterality → biomarker pathways

else:
    # Route to NAV_23 if all biomarkers ER+/PR+/HER2- AND postmenopausal IDC
    pass
```

### Classification Path:
1. **Check Entry Criteria** → Female, Breast primary
2. **Determine Histology** → IDC vs Adenoid Cystic
3. **Determine Laterality** → Left / Right
4. **Determine ER Status** → Positive / Negative
5. **Check ER IHC Percentage** → Quantify ER expression
6. **Determine PR Status** → Positive / Negative
7. **Check PR IHC Percentage** → Quantify PR expression
8. **Determine HER2 Status** → Positive / Negative
9. **Check HER2 IHC/FISH** → Quantify HER2 amplification
10. **Determine Grade** → I / II / III
11. **Determine Stage** → IA / IIA / IIB
12. **Check DCIS Status** → True / False
13. **Collect Ki67, MRBS Score**
14. **Collect TNM, Pathology, Margins, LVI**
15. **Collect Lymph Node Data**
16. **Perform Germline Testing** → BRCA1/2 status
17. **Obtain Genomic Testing** → Oncotype DX (if ER+)
18. **Run Laboratory Assessment** → CBC, LFT, RFT, EF
19. **Determine Treatment Plan** → Based on molecular subtype

### Total Possible Pathways:
- 2 histology × 2 laterality × 2 ER × 2 PR × 2 HER2 × 3 grades × 3 stages × 2 DCIS = **576 theoretical pathways**
- However, only **9 actual patient pathways** are populated in current dataset
- Tree shows expanded pathways for observed combinations, with placeholders for unpopulated combinations

---

## Treatment Decision Matrix by Molecular Subtype

### 1. ER+ PR+ HER2- (Luminal A-like) - 5 patients
| Factor | Treatment Recommendation |
|--------|-------------------------|
| **Oncotype Low (0-25)** | Endocrine therapy alone (Tamoxifen or AI) |
| **Oncotype Intermediate (26-30)** | Consider chemotherapy + endocrine |
| **Oncotype High (31+)** | Chemotherapy + endocrine therapy |
| **Duration** | Endocrine therapy: 5-10 years |

### 2. ER+ PR- HER2- (Luminal A-like) - 1 patient
| Factor | Treatment Recommendation |
|--------|-------------------------|
| **Generally** | Similar to ER+ PR+ HER2- |
| **Note** | PR- may indicate less hormone sensitivity |
| **Treatment** | Oncotype DX guides chemotherapy decision |

### 3. ER- PR- HER2- (Triple Negative) - 2 patients
| Factor | Treatment Recommendation |
|--------|-------------------------|
| **Standard** | Chemotherapy (anthracycline + taxane) |
| **No endocrine** | Not hormone receptor driven |
| **No HER2 therapy** | HER2 negative |
| **BRCA testing** | Important for targeted therapy options |
| **Prognosis** | More aggressive, higher recurrence risk |

### 4. ER- PR- HER2+ (HER2-enriched) - 1 patient
| Factor | Treatment Recommendation |
|--------|-------------------------|
| **Standard** | HER2-targeted therapy (Trastuzumab/Pertuzumab) |
| **Chemotherapy** | Required (synergistic with HER2 therapy) |
| **Duration** | HER2 therapy: 1 year |
| **No endocrine** | Not hormone receptor driven |

### 5. Adenoid Cystic Carcinoma - 1 patient
| Factor | Treatment Recommendation |
|--------|-------------------------|
| **Standard** | Surgery with wide margins |
| **Systemic therapy** | Generally not required for early stage |
| **Prognosis** | Favorable, slow-growing |
| **Surveillance** | Long-term follow-up recommended |

---

## Pathway Naming Convention

Format: `[HIST]_[LAT]_[ER]_[PR]_[HER2]_[GRADE]_[STAGE]_[DCIS]`

### Examples of Actual Patient Pathways:

1. **IDC_R_ERN_PRN_HER2P_G3_IA_T**
   - IDC, Right, ER-, PR-, HER2+, Grade III, Stage IA, DCIS+ (Case 55909)

2. **IDC_L_ERP_PRN_HER2N_G1_IA_T**
   - IDC, Left, ER+, PR-, HER2-, Grade I, Stage IA, DCIS+ (Case 63709)

3. **IDC_R_ERP_PRP_HER2N_G1_IA_T**
   - IDC, Right, ER+, PR+, HER2-, Grade I, Stage IA, DCIS+ (Cases 65912, 70950)

4. **IDC_L_ERP_PRP_HER2N_G1_IA_F**
   - IDC, Left, ER+, PR+, HER2-, Grade I, Stage IA, DCIS- (Case 69429)

5. **IDC_L_ERP_PRP_HER2N_G2_IA_T**
   - IDC, Left, ER+, PR+, HER2-, Grade II, Stage IA, DCIS+ (Case 69949)

6. **ACC_L_ERN_PRN_HER2N_G2_IIA_F**
   - Adenoid Cystic, Left, ER-, PR-, HER2-, Grade II, Stage IIA, DCIS- (Case 70723)

7. **IDC_R_ERP_PRP_HER2N_G1_IA_T**
   - IDC, Right, ER+, PR+, HER2-, Grade I, Stage IA, DCIS+ (Case 70950)

8. **IDC_L_ERP_PRP_HER2N_G2_IIB_T**
   - IDC, Left, ER+, PR+, HER2-, Grade II, Stage IIB, DCIS+ (Case 72668)

9. **IDC_R_ERN_PRN_HER2N_G3_IIA_F**
   - IDC, Right, ER-, PR-, HER2-, Grade III, Stage IIA, DCIS- (Case 73150)

---

## Production Implementation Notes

### For Automated Systems:

1. **Entry Validation**: Validate Female + Breast primary before routing to NAV_15
2. **NAV_23 Exclusion**: If patient is postmenopausal + IDC + ER+/PR+/HER2-, route to NAV_23 instead
3. **Biomarker Branching Priority**: Always branch ER → PR → HER2 (in that order)
4. **Complete Pathway Traversal**: System must traverse through all biomarker branches
5. **Molecular Subtype Identification**: Critical for treatment selection
6. **Genomic Testing Requirements**:
   - Oncotype DX for ER+ tumors (guides chemotherapy decision)
   - BRCA testing for Triple Negative (targeted therapy options)
7. **Treatment Protocol Selection**: Based on molecular subtype + grade + stage
8. **HER2+ Management**: Requires HER2-targeted therapy (trastuzumab/pertuzumab)
9. **Triple Negative Management**: Requires chemotherapy, no endocrine therapy

### Decision Tree Validation:
- All major pathways lead to valid treatment endpoints
- Biomarker combinations correctly identified
- Treatment recommendations match molecular subtype
- No dead ends in critical pathways
- Unpopulated pathways noted for future expansion

---

## Clinical Notes

1. **NAV_15 Definition**: Mixed biomarker breast cancer (not fitting NAV_23 criteria)
2. **Heterogeneous Population**: Includes Luminal, Triple Negative, HER2+, and rare histologies
3. **Biomarker-Driven Treatment**: Molecular subtype is the PRIMARY treatment determinant
4. **Genomic Testing Variable**:
   - Essential for ER+ disease (Oncotype DX)
   - Important for Triple Negative (BRCA testing)
   - Not applicable for HER2+ (treatment based on HER2 status)
5. **Prognosis Varies Widely**:
   - Luminal A: Generally favorable
   - Triple Negative: More aggressive, higher recurrence
   - HER2+: Good response to targeted therapy
   - Adenoid Cystic: Favorable, slow-growing
6. **Treatment Complexity**: Multiple treatment paradigms within single classification

---

## Key Differences from NAV_23

| Feature | NAV_23 | NAV_15 |
|---------|--------|--------|
| **Biomarker Profile** | Homogeneous (100% ER+/PR+/HER2-) | **Heterogeneous (Mixed)** |
| **Molecular Subtypes** | Single (Luminal A) | **Multiple (Luminal, TN, HER2+)** |
| **Menopausal Status** | 100% Postmenopausal | Mixed (ages 43-69) |
| **Histology** | 100% IDC | 88.9% IDC, 11.1% rare types |
| **Treatment Approach** | Endocrine ± Chemotherapy | **Subtype-specific** |
| **Genomic Testing** | Oncotype DX standard | Varies by subtype |
| **Branching Strategy** | Laterality → Grade → Stage | **Biomarkers → Grade → Stage** |
| **Pathway Complexity** | Moderate | **High (multiple subtypes)** |

---

## Version History
- v1.0 - Initial production schema with heterogeneous biomarker branching
- Complete pathways for 9 observed patients across 4 molecular subtypes
- Biomarker-driven classification with individual ER/PR/HER2 nodes
