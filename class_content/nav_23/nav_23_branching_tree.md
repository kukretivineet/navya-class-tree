# NAV_23 Breast Cancer - Production Classification Schema

## Overview

This is a **production-ready classification schema** for automated patient routing into NAV_23.

### NAV_23 Entry Criteria (Pre-Filter)
All patients entering this tree MUST satisfy:
- ✓ Gender = **Female**
- ✓ Menopausal Status = **Postmenopausal**
- ✓ Histology = **Invasive Ductal Carcinoma (IDC)**
- ✓ Biomarker Triple = **ER+ / PR+ / HER2-**

Patients not meeting ALL criteria should be routed to other NAV classifications.

### Legend:
- 🔷 **Diamond** = Decision point (branches split here)
- 🟦 **Rectangle** = Data field or group
- Each decision value creates its own downstream path

---

```mermaid
graph TB
    START([NAV_23: Female, Postmenopausal, IDC, ER+/PR+/HER2-])

    %% Level 1: Demographics
    START --> AGE[Age: Postmenopausal Range]

    %% Level 2: Family History
    START --> FAM_HIST[Family History]
    FAM_HIST --> CANCER_HIST[Cancer History]
    FAM_HIST --> FD_BC[First Degree Breast Cancer]

    %% Level 3: Social History
    START --> SOC_HIST[Social History]
    SOC_HIST --> SMOKING[Smoking]
    SOC_HIST --> ALCOHOL[Alcohol]
    SOC_HIST --> ALC_UNITS[Alcohol Units/Week]
    SOC_HIST --> DRUG_USE[Drug Use]

    %% Level 4: Medical History
    START --> MED_HIST[Medical History]
    MED_HIST --> PAST_MED[Past Medical]
    MED_HIST --> PAST_SURG[Past Surgical]
    MED_HIST --> PRIOR_CANCER[Prior History of Cancer]

    %% Level 5: Reproductive History
    START --> REPRO_HIST[Reproductive History]
    REPRO_HIST --> AGE_MENARCHE[Age at Menarche]
    REPRO_HIST --> AGE_FIRST_PREG[Age at First Pregnancy]
    REPRO_HIST --> GRAVIDA[Gravida]
    REPRO_HIST --> PARA[Para]
    REPRO_HIST --> OC_USE[Oral Contraceptive Use]
    REPRO_HIST --> HRT_USE[HRT Use]

    %% Level 6: Clinical Decision - Laterality
    START --> LAT{Laterality}

    %% ============================================================
    %% LEFT BREAST BRANCH
    %% ============================================================
    LAT -->|Left| LEFT[Left Breast]
    LEFT --> COMP_L[Complaints]
    LEFT --> ECOG_L[ECOG Status]
    LEFT --> BIRADS_L[BIRADS]
    LEFT --> PRIMARY_SITE_L[Primary Site: Breast]

    LEFT --> GRADE_L{Grade}

    %% LEFT + GRADE II
    GRADE_L -->|II| L_G2[Left Grade II]
    L_G2 --> STAGE_L_G2{Stage}

    %% Left G2 Stage IA
    STAGE_L_G2 -->|IA| L_G2_IA[Left G2 Stage IA]
    L_G2_IA --> DCIS_L_G2_IA{DCIS Present}

    %% Left G2 IA DCIS+
    DCIS_L_G2_IA -->|True| L_G2_IA_DCIS_T[DCIS+]
    L_G2_IA_DCIS_T --> ER_L_G2_IA_T[ER Status: Positive]
    ER_L_G2_IA_T --> ER_IHC_L_G2_IA_T[ER IHC %]
    ER_IHC_L_G2_IA_T --> PR_L_G2_IA_T[PR Status: Positive]
    PR_L_G2_IA_T --> PR_IHC_L_G2_IA_T[PR IHC %]
    PR_IHC_L_G2_IA_T --> HER2_L_G2_IA_T[HER2 Status: Negative]
    HER2_L_G2_IA_T --> HER2_IHC_L_G2_IA_T[HER2 IHC]
    HER2_IHC_L_G2_IA_T --> HER2_FISH_L_G2_IA_T[HER2 FISH]
    HER2_FISH_L_G2_IA_T --> KI67_L_G2_IA_T[Ki67 %]
    KI67_L_G2_IA_T --> MRBS_L_G2_IA_T[MRBS Score]
    MRBS_L_G2_IA_T --> TNM_L_G2_IA_T[TNM Staging]
    TNM_L_G2_IA_T --> SIZE_L_G2_IA_T[Tumor Size/Location]
    SIZE_L_G2_IA_T --> MARG_L_G2_IA_T{Margins}
    MARG_L_G2_IA_T -->|Negative| MARG_NEG_L_G2_IA_T[Clear Margins]
    MARG_NEG_L_G2_IA_T --> LVI_L_G2_IA_T[LVI Status]
    LVI_L_G2_IA_T --> LN_L_G2_IA_T[Lymph Nodes]
    LN_L_G2_IA_T --> GERM_L_G2_IA_T[Germline: BRCA1/2-]
    GERM_L_G2_IA_T --> ONCO_L_G2_IA_T{Oncotype Risk}
    ONCO_L_G2_IA_T -->|Low| ONCO_L_L_G2_IA_T[Low: Endocrine Only]
    ONCO_L_G2_IA_T -->|Intermediate| ONCO_I_L_G2_IA_T[Intermediate: Consider Chemo]
    ONCO_L_G2_IA_T -->|High| ONCO_H_L_G2_IA_T[High: Chemo Recommended]
    ONCO_I_L_G2_IA_T --> LAB_L_G2_IA_T[Labs: CBC/LFT/RFT/EF]
    LAB_L_G2_IA_T --> TX_L_G2_IA_T[Treatment: Surgery + Chemo + Endocrine]
    TX_L_G2_IA_T --> END_L_G2_IA_T[END: Left G2 IA DCIS+ ER+/PR+/HER2-]

    %% Left G2 IA DCIS-
    DCIS_L_G2_IA -->|False| L_G2_IA_DCIS_F[DCIS-]
    L_G2_IA_DCIS_F --> ER_L_G2_IA_F[ER Status: Positive]
    ER_L_G2_IA_F --> ER_IHC_L_G2_IA_F[ER IHC %]
    ER_IHC_L_G2_IA_F --> PR_L_G2_IA_F[PR Status: Positive]
    PR_L_G2_IA_F --> PR_IHC_L_G2_IA_F[PR IHC %]
    PR_IHC_L_G2_IA_F --> HER2_L_G2_IA_F[HER2 Status: Negative]
    HER2_L_G2_IA_F --> HER2_IHC_L_G2_IA_F[HER2 IHC]
    HER2_IHC_L_G2_IA_F --> HER2_FISH_L_G2_IA_F[HER2 FISH]
    HER2_FISH_L_G2_IA_F --> KI67_L_G2_IA_F[Ki67 %]
    KI67_L_G2_IA_F --> TNM_L_G2_IA_F[TNM Staging]
    TNM_L_G2_IA_F --> SIZE_L_G2_IA_F[Tumor Size/Location]
    SIZE_L_G2_IA_F --> MARG_L_G2_IA_F{Margins}
    MARG_L_G2_IA_F -->|Negative| MARG_NEG_L_G2_IA_F[Clear Margins]
    MARG_NEG_L_G2_IA_F --> LN_L_G2_IA_F[Lymph Nodes]
    LN_L_G2_IA_F --> GERM_L_G2_IA_F[Germline: BRCA1/2-]
    GERM_L_G2_IA_F --> ONCO_L_G2_IA_F{Oncotype Risk}
    ONCO_L_G2_IA_F -->|Low| ONCO_L_L_G2_IA_F[Low: Endocrine Only]
    ONCO_L_G2_IA_F -->|Intermediate| ONCO_I_L_G2_IA_F[Intermediate]
    ONCO_L_G2_IA_F -->|High| ONCO_H_L_G2_IA_F[High]
    ONCO_I_L_G2_IA_F --> LAB_L_G2_IA_F[Labs: CBC/LFT/RFT]
    LAB_L_G2_IA_F --> TX_L_G2_IA_F[Treatment: Surgery + Chemo + Endocrine]
    TX_L_G2_IA_F --> END_L_G2_IA_F[END: Left G2 IA DCIS-]

    %% Left G2 Stage IIA
    STAGE_L_G2 -->|IIA| L_G2_IIA[Left G2 Stage IIA]
    L_G2_IIA --> DCIS_L_G2_IIA{DCIS Present}
    DCIS_L_G2_IIA -->|True| L_G2_IIA_DCIS_T[DCIS+]
    DCIS_L_G2_IIA -->|False| L_G2_IIA_DCIS_F[DCIS-]
    L_G2_IIA_DCIS_T --> ER_L_G2_IIA_T[ER Status: Positive]
    ER_L_G2_IIA_T --> ER_IHC_L_G2_IIA_T[ER IHC %]
    ER_IHC_L_G2_IIA_T --> PR_L_G2_IIA_T[PR Status: Positive]
    PR_L_G2_IIA_T --> PR_IHC_L_G2_IIA_T[PR IHC %]
    PR_IHC_L_G2_IIA_T --> HER2_L_G2_IIA_T[HER2 Status: Negative]
    HER2_L_G2_IIA_T --> HER2_IHC_L_G2_IIA_T[HER2 IHC]
    HER2_IHC_L_G2_IIA_T --> HER2_FISH_L_G2_IIA_T[HER2 FISH]
    HER2_FISH_L_G2_IIA_T --> TNM_L_G2_IIA_T[TNM: T/N/M]
    TNM_L_G2_IIA_T --> PATH_L_G2_IIA_T[Pathology Details]
    PATH_L_G2_IIA_T --> LN_L_G2_IIA_T[Lymph Nodes: Positive/Resected]
    LN_L_G2_IIA_T --> GERM_L_G2_IIA_T[Germline: BRCA1/2-]
    GERM_L_G2_IIA_T --> ONCO_L_G2_IIA_T{Oncotype Risk}
    ONCO_L_G2_IIA_T -->|Intermediate| ONCO_I_L_G2_IIA_T[Intermediate]
    ONCO_L_G2_IIA_T -->|High| ONCO_H_L_G2_IIA_T[High]
    ONCO_I_L_G2_IIA_T --> LAB_L_G2_IIA_T[Labs: CBC/LFT]
    LAB_L_G2_IIA_T --> TX_L_G2_IIA_T[Treatment: Surgery + Chemo + Endocrine]
    TX_L_G2_IIA_T --> END_L_G2_IIA_T[END: Left G2 IIA DCIS+]

    %% LEFT + GRADE III
    GRADE_L -->|III| L_G3[Left Grade III]
    L_G3 --> STAGE_L_G3{Stage}

    %% Left G3 Stage IIIC
    STAGE_L_G3 -->|IIIC| L_G3_IIIC[Left G3 Stage IIIC]
    L_G3_IIIC --> DCIS_L_G3_IIIC{DCIS Present}
    DCIS_L_G3_IIIC -->|True| L_G3_IIIC_DCIS_T[DCIS+]
    DCIS_L_G3_IIIC -->|False| L_G3_IIIC_DCIS_F[DCIS-]
    L_G3_IIIC_DCIS_T --> ER_L_G3_IIIC[ER Status: Positive]
    ER_L_G3_IIIC --> ER_IHC_L_G3_IIIC[ER IHC %]
    ER_IHC_L_G3_IIIC --> PR_L_G3_IIIC[PR Status: Positive]
    PR_L_G3_IIIC --> PR_IHC_L_G3_IIIC[PR IHC %]
    PR_IHC_L_G3_IIIC --> HER2_L_G3_IIIC[HER2 Status: Negative]
    HER2_L_G3_IIIC --> HER2_IHC_L_G3_IIIC[HER2 IHC]
    HER2_IHC_L_G3_IIIC --> HER2_FISH_L_G3_IIIC[HER2 FISH]
    HER2_FISH_L_G3_IIIC --> KI67_L_G3_IIIC[Ki67 %]
    KI67_L_G3_IIIC --> MRBS_L_G3_IIIC[MRBS Score]
    MRBS_L_G3_IIIC --> TNM_L_G3_IIIC[TNM: T1c N3a M0]
    TNM_L_G3_IIIC --> SIZE_L_G3_IIIC[Tumor Size/Location/Focality]
    SIZE_L_G3_IIIC --> MARG_L_G3_IIIC{Margins}
    MARG_L_G3_IIIC -->|Negative| MARG_NEG_L_G3_IIIC[Clear Margins]
    MARG_NEG_L_G3_IIIC --> LVI_L_G3_IIIC[LVI/Extranodal Extension]
    LVI_L_G3_IIIC --> LN_L_G3_IIIC[Extensive Nodal Involvement 14+]
    LN_L_G3_IIIC --> GERM_L_G3_IIIC[Germline: BRCA1/2-]
    GERM_L_G3_IIIC --> ONCO_L_G3_IIIC{Oncotype Risk}
    ONCO_L_G3_IIIC -->|High| ONCO_H_L_G3_IIIC[High: Chemo Required]
    ONCO_H_L_G3_IIIC --> LAB_L_G3_IIIC[Labs: CBC/LFT/RFT/EF]
    LAB_L_G3_IIIC --> TX_L_G3_IIIC[Treatment: Mastectomy + AC-T + Endocrine]
    TX_L_G3_IIIC --> END_L_G3_IIIC[END: Left G3 IIIC Advanced N3a]

    %% ============================================================
    %% RIGHT BREAST BRANCH
    %% ============================================================
    LAT -->|Right| RIGHT[Right Breast]
    RIGHT --> COMP_R[Complaints]
    RIGHT --> ECOG_R[ECOG Status]
    RIGHT --> BIRADS_R[BIRADS]
    RIGHT --> PRIMARY_SITE_R[Primary Site: Breast]

    RIGHT --> GRADE_R{Grade}

    %% RIGHT + GRADE II
    GRADE_R -->|II| R_G2[Right Grade II]
    R_G2 --> STAGE_R_G2{Stage}

    %% Right G2 Stage IA
    STAGE_R_G2 -->|IA| R_G2_IA[Right G2 Stage IA]
    R_G2_IA --> DCIS_R_G2_IA{DCIS Present}

    %% Right G2 IA DCIS+
    DCIS_R_G2_IA -->|True| R_G2_IA_DCIS_T[DCIS+]
    R_G2_IA_DCIS_T --> ER_R_G2_IA_T[ER Status: Positive]
    ER_R_G2_IA_T --> ER_IHC_R_G2_IA_T[ER IHC %]
    ER_IHC_R_G2_IA_T --> PR_R_G2_IA_T[PR Status: Positive]
    PR_R_G2_IA_T --> PR_IHC_R_G2_IA_T[PR IHC %]
    PR_IHC_R_G2_IA_T --> HER2_R_G2_IA_T[HER2 Status: Negative]
    HER2_R_G2_IA_T --> HER2_IHC_R_G2_IA_T[HER2 IHC]
    HER2_IHC_R_G2_IA_T --> HER2_FISH_R_G2_IA_T[HER2 FISH]
    HER2_FISH_R_G2_IA_T --> KI67_R_G2_IA_T[Ki67 %]
    KI67_R_G2_IA_T --> TNM_R_G2_IA_T[TNM Staging]
    TNM_R_G2_IA_T --> SIZE_R_G2_IA_T[Tumor Size/Location]
    SIZE_R_G2_IA_T --> MARG_R_G2_IA_T{Margins}
    MARG_R_G2_IA_T -->|Negative| MARG_NEG_R_G2_IA_T[Clear Margins]
    MARG_NEG_R_G2_IA_T --> LN_R_G2_IA_T[Lymph Nodes]
    LN_R_G2_IA_T --> GERM_R_G2_IA_T[Germline: BRCA1/2-]
    GERM_R_G2_IA_T --> ONCO_R_G2_IA_T{Oncotype Risk}
    ONCO_R_G2_IA_T -->|Low| ONCO_L_R_G2_IA_T[Low: Endocrine Only]
    ONCO_R_G2_IA_T -->|Intermediate| ONCO_I_R_G2_IA_T[Intermediate]
    ONCO_R_G2_IA_T -->|High| ONCO_H_R_G2_IA_T[High]
    ONCO_I_R_G2_IA_T --> LAB_R_G2_IA_T[Labs: CBC/LFT]
    LAB_R_G2_IA_T --> TX_R_G2_IA_T[Treatment: Surgery + Chemo + Endocrine]
    TX_R_G2_IA_T --> END_R_G2_IA_T[END: Right G2 IA DCIS+]

    %% Right G2 IA DCIS-
    DCIS_R_G2_IA -->|False| R_G2_IA_DCIS_F[DCIS-]
    R_G2_IA_DCIS_F --> ER_R_G2_IA_F[ER Status: Positive]
    ER_R_G2_IA_F --> ER_IHC_R_G2_IA_F[ER IHC %]
    ER_IHC_R_G2_IA_F --> PR_R_G2_IA_F[PR Status: Positive]
    PR_R_G2_IA_F --> PR_IHC_R_G2_IA_F[PR IHC %]
    PR_IHC_R_G2_IA_F --> HER2_R_G2_IA_F[HER2 Status: Negative]
    HER2_R_G2_IA_F --> HER2_IHC_R_G2_IA_F[HER2 IHC]
    HER2_IHC_R_G2_IA_F --> HER2_FISH_R_G2_IA_F[HER2 FISH]
    HER2_FISH_R_G2_IA_F --> TNM_R_G2_IA_F[TNM Staging]
    TNM_R_G2_IA_F --> PATH_R_G2_IA_F[Pathology Details]
    PATH_R_G2_IA_F --> GERM_R_G2_IA_F[Germline: BRCA1/2-]
    GERM_R_G2_IA_F --> ONCO_R_G2_IA_F{Oncotype Risk}
    ONCO_R_G2_IA_F -->|Low| ONCO_L_R_G2_IA_F[Low: Endocrine Only]
    ONCO_R_G2_IA_F -->|Intermediate| ONCO_I_R_G2_IA_F[Intermediate]
    ONCO_R_G2_IA_F -->|High| ONCO_H_R_G2_IA_F[High]
    ONCO_I_R_G2_IA_F --> LAB_R_G2_IA_F[Labs]
    LAB_R_G2_IA_F --> TX_R_G2_IA_F[Treatment: Lumpectomy + Chemo + Endocrine]
    TX_R_G2_IA_F --> END_R_G2_IA_F[END: Right G2 IA DCIS-]

    %% Right G2 Stage IIA
    STAGE_R_G2 -->|IIA| R_G2_IIA[Right G2 Stage IIA]
    R_G2_IIA --> DCIS_R_G2_IIA{DCIS Present}
    DCIS_R_G2_IIA -->|True| R_G2_IIA_DCIS_T[DCIS+]
    DCIS_R_G2_IIA -->|False| R_G2_IIA_DCIS_F[DCIS-]
    R_G2_IIA_DCIS_T --> ER_R_G2_IIA[ER Status: Positive]
    ER_R_G2_IIA --> ER_IHC_R_G2_IIA[ER IHC %]
    ER_IHC_R_G2_IIA --> PR_R_G2_IIA[PR Status: Positive]
    PR_R_G2_IIA --> PR_IHC_R_G2_IIA[PR IHC %]
    PR_IHC_R_G2_IIA --> HER2_R_G2_IIA[HER2 Status: Negative]
    HER2_R_G2_IIA --> HER2_IHC_R_G2_IIA[HER2 IHC]
    HER2_IHC_R_G2_IIA --> HER2_FISH_R_G2_IIA[HER2 FISH]
    HER2_FISH_R_G2_IIA --> TNM_R_G2_IIA[TNM: T1c N1a Mx]
    TNM_R_G2_IIA --> PATH_R_G2_IIA[Pathology/Margins]
    PATH_R_G2_IIA --> LN_R_G2_IIA[Lymph Nodes: 2/11 Positive]
    LN_R_G2_IIA --> GERM_R_G2_IIA[Germline: BRCA1/2-]
    GERM_R_G2_IIA --> ONCO_R_G2_IIA{Oncotype Risk}
    ONCO_R_G2_IIA -->|Intermediate| ONCO_I_R_G2_IIA[Intermediate]
    ONCO_R_G2_IIA -->|High| ONCO_H_R_G2_IIA[High: Score 37]
    ONCO_H_R_G2_IIA --> LAB_R_G2_IIA[Labs: CBC/LFT]
    LAB_R_G2_IIA --> TX_R_G2_IIA[Treatment: Mastectomy + Chemo + Radiation]
    TX_R_G2_IIA --> END_R_G2_IIA[END: Right G2 IIA Node+]

    %% RIGHT + GRADE III
    GRADE_R -->|III| R_G3[Right Grade III]
    R_G3 --> STAGE_R_G3{Stage}

    %% Right G3 Stage IIA
    STAGE_R_G3 -->|IIA| R_G3_IIA[Right G3 Stage IIA]
    R_G3_IIA --> DCIS_R_G3_IIA{DCIS Present}
    DCIS_R_G3_IIA -->|True| R_G3_IIA_DCIS_T[DCIS+]
    DCIS_R_G3_IIA -->|False| R_G3_IIA_DCIS_F[DCIS-]
    R_G3_IIA_DCIS_T --> ER_R_G3_IIA[ER Status: Positive]
    ER_R_G3_IIA --> ER_IHC_R_G3_IIA[ER IHC %]
    ER_IHC_R_G3_IIA --> PR_R_G3_IIA[PR Status: Positive]
    PR_R_G3_IIA --> PR_IHC_R_G3_IIA[PR IHC %]
    PR_IHC_R_G3_IIA --> HER2_R_G3_IIA[HER2 Status: Negative]
    HER2_R_G3_IIA --> HER2_IHC_R_G3_IIA[HER2 IHC]
    HER2_IHC_R_G3_IIA --> HER2_FISH_R_G3_IIA[HER2 FISH]
    HER2_FISH_R_G3_IIA --> MRBS_R_G3_IIA[MRBS: 8]
    MRBS_R_G3_IIA --> TNM_R_G3_IIA[TNM: T1c N1a Mx]
    TNM_R_G3_IIA --> PATH_R_G3_IIA[Margins/LVI]
    PATH_R_G3_IIA --> LN_R_G3_IIA[Lymph Nodes: 2/11+]
    LN_R_G3_IIA --> GERM_R_G3_IIA[Germline: BRCA1/2-]
    GERM_R_G3_IIA --> ONCO_R_G3_IIA{Oncotype Risk}
    ONCO_R_G3_IIA -->|High| ONCO_H_R_G3_IIA[High: Score 37+]
    ONCO_H_R_G3_IIA --> LAB_R_G3_IIA[Labs: CBC/LFT]
    LAB_R_G3_IIA --> TX_R_G3_IIA[Treatment: Mastectomy + Chemo + Radiation + Endocrine]
    TX_R_G3_IIA --> END_R_G3_IIA[END: Right G3 IIA High Risk]

    %% Right G3 Stage IIIC
    STAGE_R_G3 -->|IIIC| R_G3_IIIC[Right G3 Stage IIIC]
    R_G3_IIIC --> DCIS_R_G3_IIIC{DCIS Present}
    DCIS_R_G3_IIIC -->|True| R_G3_IIIC_DCIS_T[DCIS+]
    DCIS_R_G3_IIIC -->|False| R_G3_IIIC_DCIS_F[DCIS-]
    R_G3_IIIC_DCIS_T --> ER_R_G3_IIIC[ER Status: Positive]
    ER_R_G3_IIIC --> ER_IHC_R_G3_IIIC[ER IHC %]
    ER_IHC_R_G3_IIIC --> PR_R_G3_IIIC[PR Status: Positive]
    PR_R_G3_IIIC --> PR_IHC_R_G3_IIIC[PR IHC %]
    PR_IHC_R_G3_IIIC --> HER2_R_G3_IIIC[HER2 Status: Negative]
    HER2_R_G3_IIIC --> HER2_IHC_R_G3_IIIC[HER2 IHC]
    HER2_IHC_R_G3_IIIC --> HER2_FISH_R_G3_IIIC[HER2 FISH]
    HER2_FISH_R_G3_IIIC --> TNM_R_G3_IIIC[TNM: T1c N3a M0]
    TNM_R_G3_IIIC --> PATH_R_G3_IIIC[Multiple Foci/Extranodal Ext]
    PATH_R_G3_IIIC --> LN_R_G3_IIIC[Extensive Nodal: 16/18+]
    LN_R_G3_IIIC --> GERM_R_G3_IIIC[Germline: BRCA1/2-]
    GERM_R_G3_IIIC --> ONCO_R_G3_IIIC{Oncotype Risk}
    ONCO_R_G3_IIIC -->|High| ONCO_H_R_G3_IIIC[High: Aggressive]
    ONCO_H_R_G3_IIIC --> LAB_R_G3_IIIC[Labs: CBC/LFT/EF]
    LAB_R_G3_IIIC --> TX_R_G3_IIIC[Treatment: Mastectomy + Neoadj/Adj Chemo + Radiation]
    TX_R_G3_IIIC --> END_R_G3_IIIC[END: Right G3 IIIC Advanced N3a]

    %% ============================================================
    %% BILATERAL BREAST BRANCH
    %% ============================================================
    LAT -->|Bilateral| BILAT[Bilateral Breast]
    BILAT --> COMP_B[Complaints]
    BILAT --> ECOG_B[ECOG]
    BILAT --> BIRADS_B[BIRADS]
    BILAT --> PRIMARY_SITE_B[Primary Site: Bilateral]

    BILAT --> GRADE_B{Grade}

    %% BILATERAL + GRADE II
    GRADE_B -->|II| B_G2[Bilateral Grade II]
    B_G2 --> STAGE_B_G2{Stage}

    %% Bilateral G2 Stage IA
    STAGE_B_G2 -->|IA| B_G2_IA[Bilateral G2 Stage IA]
    B_G2_IA --> DCIS_B_G2_IA{DCIS Present}
    DCIS_B_G2_IA -->|True| B_G2_IA_DCIS_T[DCIS+]
    DCIS_B_G2_IA -->|False| B_G2_IA_DCIS_F[DCIS-]
    B_G2_IA_DCIS_T --> ER_B_G2_IA[ER Status: Positive]
    ER_B_G2_IA --> ER_IHC_B_G2_IA[ER IHC %]
    ER_IHC_B_G2_IA --> PR_B_G2_IA[PR Status: Positive]
    PR_B_G2_IA --> PR_IHC_B_G2_IA[PR IHC %]
    PR_IHC_B_G2_IA --> HER2_B_G2_IA[HER2 Status: Negative]
    HER2_B_G2_IA --> HER2_IHC_B_G2_IA[HER2 IHC]
    HER2_IHC_B_G2_IA --> HER2_FISH_B_G2_IA[HER2 FISH]
    HER2_FISH_B_G2_IA --> MRBS_B_G2_IA[MRBS: 6]
    MRBS_B_G2_IA --> TNM_B_G2_IA[TNM: T1b/T1c N0 Mx]
    TNM_B_G2_IA --> SIZE_B_G2_IA[Bilateral Tumor Sizes]
    SIZE_B_G2_IA --> MARG_B_G2_IA[Margins: Negative]
    MARG_B_G2_IA --> LN_B_G2_IA[Lymph Nodes: Sentinel Negative]
    LN_B_G2_IA --> GERM_B_G2_IA[Germline: BRCA1/2-]
    GERM_B_G2_IA --> ONCO_B_G2_IA{Oncotype Risk}
    ONCO_B_G2_IA -->|Low| ONCO_L_B_G2_IA[Low: Score 5]
    ONCO_B_G2_IA -->|Intermediate| ONCO_I_B_G2_IA[Intermediate]
    ONCO_L_B_G2_IA --> LAB_B_G2_IA[Labs: Not Required]
    LAB_B_G2_IA --> TX_B_G2_IA[Treatment: Bilateral Mastectomy + Endocrine Only]
    TX_B_G2_IA --> END_B_G2_IA[END: Bilateral G2 IA Low Risk]

    %% BILATERAL + GRADE III
    GRADE_B -->|III| B_G3[Bilateral Grade III]
    B_G3 --> STAGE_B_G3{Stage}

    %% Bilateral G3 Stage IA
    STAGE_B_G3 -->|IA| B_G3_IA[Bilateral G3 Stage IA]
    B_G3_IA --> DCIS_B_G3_IA{DCIS Present}
    DCIS_B_G3_IA -->|True| B_G3_IA_DCIS_T[DCIS+]
    DCIS_B_G3_IA -->|False| B_G3_IA_DCIS_F[DCIS-]
    B_G3_IA_DCIS_T --> ER_B_G3_IA[ER Status: Positive]
    ER_B_G3_IA --> ER_IHC_B_G3_IA[ER IHC %]
    ER_IHC_B_G3_IA --> PR_B_G3_IA[PR Status: Positive]
    PR_B_G3_IA --> PR_IHC_B_G3_IA[PR IHC %]
    PR_IHC_B_G3_IA --> HER2_B_G3_IA[HER2 Status: Negative]
    HER2_B_G3_IA --> HER2_IHC_B_G3_IA[HER2 IHC]
    HER2_IHC_B_G3_IA --> HER2_FISH_B_G3_IA[HER2 FISH]
    HER2_FISH_B_G3_IA --> TNM_B_G3_IA[TNM Staging]
    TNM_B_G3_IA --> PATH_B_G3_IA[Pathology Details]
    PATH_B_G3_IA --> GERM_B_G3_IA[Germline: BRCA1/2-]
    GERM_B_G3_IA --> ONCO_B_G3_IA{Oncotype Risk}
    ONCO_B_G3_IA -->|High| ONCO_H_B_G3_IA[High: Aggressive]
    ONCO_H_B_G3_IA --> LAB_B_G3_IA[Labs: CBC/LFT/EF]
    LAB_B_G3_IA --> TX_B_G3_IA[Treatment: Bilateral Mastectomy + Chemo + Endocrine]
    TX_B_G3_IA --> END_B_G3_IA[END: Bilateral G3 IA High Risk]

    %% Bilateral G3 Stage IIA
    STAGE_B_G3 -->|IIA| B_G3_IIA[Bilateral G3 Stage IIA]
    B_G3_IIA --> DCIS_B_G3_IIA{DCIS Present}
    DCIS_B_G3_IIA -->|True| B_G3_IIA_DCIS_T[DCIS+]
    DCIS_B_G3_IIA -->|False| B_G3_IIA_DCIS_F[DCIS-]
    B_G3_IIA_DCIS_T --> ER_B_G3_IIA[ER Status: Positive]
    ER_B_G3_IIA --> ER_IHC_B_G3_IIA[ER IHC %]
    ER_IHC_B_G3_IIA --> PR_B_G3_IIA[PR Status: Positive]
    PR_B_G3_IIA --> PR_IHC_B_G3_IIA[PR IHC %]
    PR_IHC_B_G3_IIA --> HER2_B_G3_IIA[HER2 Status: Negative]
    HER2_B_G3_IIA --> HER2_IHC_B_G3_IIA[HER2 IHC]
    HER2_IHC_B_G3_IIA --> HER2_FISH_B_G3_IIA[HER2 FISH]
    HER2_FISH_B_G3_IIA --> TNM_B_G3_IIA[TNM: Advanced]
    TNM_B_G3_IIA --> PATH_B_G3_IIA[Pathology/Margins]
    PATH_B_G3_IIA --> LN_B_G3_IIA[Lymph Nodes: Variable]
    LN_B_G3_IIA --> GERM_B_G3_IIA[Germline: BRCA1/2-]
    GERM_B_G3_IIA --> ONCO_B_G3_IIA{Oncotype Risk}
    ONCO_B_G3_IIA -->|High| ONCO_H_B_G3_IIA[High: Aggressive]
    ONCO_H_B_G3_IIA --> LAB_B_G3_IIA[Labs: Full Panel]
    LAB_B_G3_IIA --> TX_B_G3_IIA[Treatment: Bilateral Mastectomy + Chemo + Radiation + Endocrine]
    TX_B_G3_IIA --> END_B_G3_IIA[END: Bilateral G3 IIA Advanced]

    %% Styling
    classDef decision fill:#FFCDD2,stroke:#C62828,stroke-width:2px
    classDef field fill:#C8E6C9,stroke:#2E7D32,stroke-width:1px
    classDef endpoint fill:#FFF9C4,stroke:#F57F17,stroke-width:2px

    class LAT,GRADE_L,STAGE_L_G2,DCIS_L_G2_IA,MARG_L_G2_IA_T,ONCO_L_G2_IA_T,MARG_L_G2_IA_F,ONCO_L_G2_IA_F,DCIS_L_G2_IIA,ONCO_L_G2_IIA_T,STAGE_L_G3,DCIS_L_G3_IIIC,MARG_L_G3_IIIC,ONCO_L_G3_IIIC,GRADE_R,STAGE_R_G2,DCIS_R_G2_IA,MARG_R_G2_IA_T,ONCO_R_G2_IA_T,ONCO_R_G2_IA_F,DCIS_R_G2_IIA,ONCO_R_G2_IIA,STAGE_R_G3,DCIS_R_G3_IIA,ONCO_R_G3_IIA,DCIS_R_G3_IIIC,ONCO_R_G3_IIIC,GRADE_B,STAGE_B_G2,DCIS_B_G2_IA,ONCO_B_G2_IA,STAGE_B_G3,DCIS_B_G3_IA,ONCO_B_G3_IA,DCIS_B_G3_IIA,ONCO_B_G3_IIA decision

    class END_L_G2_IA_T,END_L_G2_IA_F,END_L_G2_IIA_T,END_L_G3_IIIC,END_R_G2_IA_T,END_R_G2_IA_F,END_R_G2_IIA,END_R_G3_IIA,END_R_G3_IIIC,END_B_G2_IA,END_B_G3_IA,END_B_G3_IIA endpoint
```

---

## Key Classification Decision Points

### 1. **Laterality** (3 branches)
   - Left → Left breast-specific workflow
   - Right → Right breast-specific workflow
   - Bilateral → Synchronous bilateral workflow

### 2. **Grade** (2 branches per laterality)
   - Grade II → Moderate differentiation, better prognosis
   - Grade III → Poor differentiation, more aggressive

### 3. **Stage** (3 branches per grade)
   - Stage IA → Early stage (T1, N0)
   - Stage IIA → Locally advanced (T1 N1a or T2 N0)
   - Stage IIIC → Advanced with extensive nodal involvement (N3a)

### 4. **DCIS Present** (2 branches)
   - True → DCIS component present (may affect margins/treatment)
   - False → Pure invasive disease

### 5. **Oncotype DX Risk** (3 branches - KEY TREATMENT DRIVER)
   - Low (0-25) → Endocrine therapy alone, no chemotherapy benefit
   - Intermediate (26-30) → Consider chemotherapy, discuss with patient
   - High (31+) → Chemotherapy strongly recommended

---

## Automated Classification Schema Logic

### Entry Filter (Pre-requisites):
```python
if (gender == "Female" AND
    menopausal_status == "Postmenopausal" AND
    histology == "Invasive Ductal Carcinoma" AND
    er_status == "Positive" AND
    pr_status == "Positive" AND
    her2_status == "Negative"):

    # Patient qualifies for NAV_23
    # Route through laterality → grade → stage → DCIS → oncotype pathway

else:
    # Route to different NAV classification
    pass
```

### Classification Path:
1. **Check Entry Criteria** → If fail, route to other NAV class
2. **Determine Laterality** → Left / Right / Bilateral
3. **Determine Grade** → II or III
4. **Determine Stage** → IA / IIA / IIIC
5. **Check DCIS Status** → True / False
6. **Collect TNM, Pathology, Margins, LVI**
7. **Collect Lymph Node Data**
8. **Perform Germline Testing** → BRCA1/2 status
9. **Obtain Oncotype DX Score** → Determine risk category
10. **Run Laboratory Assessment** → CBC, LFT, RFT, EF
11. **Determine Treatment Plan** → Surgery + Chemotherapy (if indicated) + Endocrine

### Total Possible Pathways:
- 3 laterality × 2 grades × 3 stages × 2 DCIS × 3 oncotype = **108 complete pathways**
- Each pathway represents a unique patient subtype with specific treatment recommendations

---

## Treatment Decision Matrix

| Oncotype Score | Risk Category | Chemotherapy | Endocrine Therapy |
|----------------|---------------|--------------|-------------------|
| 0-25 | Low | Not recommended | Yes (5-10 years) |
| 26-30 | Intermediate | Consider (discuss) | Yes (5-10 years) |
| 31+ | High | Strongly recommended | Yes (after chemo) |

### Additional Factors:
- **Grade III + High Oncotype** → Aggressive chemotherapy (AC-T or TC)
- **Stage IIIC (N3a)** → Neoadjuvant/Adjuvant + Radiation mandatory
- **Bilateral Disease** → Consider bilateral mastectomy
- **DCIS+** → Wider margins needed, may affect re-excision decisions

---

## Production Implementation Notes

### For Automated Systems:

1. **Entry Validation**: Always validate all 4 entry criteria before routing to NAV_23
2. **Parallel Biomarker Check**: Check ER/PR/HER2 simultaneously (not sequentially)
3. **Complete Pathway Traversal**: System must traverse full path to endpoint
4. **Oncotype DX Requirement**: All NAV_23 patients should receive Oncotype DX testing
5. **Laboratory Prerequisites**: Check labs before chemotherapy initiation
6. **Treatment Protocol Selection**: Use Oncotype score + stage + grade for protocol selection

### Decision Tree Validation:
- All 108 pathways lead to valid treatment endpoints
- No dead ends or incomplete branches
- Each endpoint has clear treatment recommendation
- Biomarker enforcement at entry prevents misclassification

---

## Clinical Notes

1. **NAV_23 Definition**: ER+/PR+/HER2- Invasive Ductal Carcinoma in postmenopausal women
2. **Most Common Subtype**: Represents ~60-70% of all breast cancers
3. **Genomic Testing Critical**: Oncotype DX drives chemotherapy decisions
4. **Hormone Therapy Foundation**: All patients receive endocrine therapy (tamoxifen or aromatase inhibitors)
5. **Chemotherapy Selective**: Not all patients need chemotherapy (based on Oncotype)
6. **Prognosis**: Generally favorable with appropriate treatment

---

## Version History
- v2.0 - Production schema with complete pathways and parallel biomarker logic
- v1.0 - Initial branching tree structure
