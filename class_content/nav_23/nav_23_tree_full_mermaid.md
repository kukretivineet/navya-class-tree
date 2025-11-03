# NAV_23 Breast Cancer - Full Hierarchical Tree

## Complete Tree Structure

This diagram shows the complete hierarchical organization of all 106 atomic fact fields.

### Legend:
- 🟦 **Blue Rounded** = Root node
- 🟨 **Yellow Rounded** = Group nodes (categories)
- 🔴 **Red Diamond** = Decision point (creates branches) ⚡
- 🟩 **Green Rectangle** = Field (atomic fact)

```mermaid
graph TB
    %% Root
    START([Breast Cancer Patient]):::root

    %% Demographics
    START --> DEMO[[Demographics]]:::group
    DEMO --> AGE[age]:::field
    DEMO --> GENDER[gender]:::field

    %% Clinical Presentation
    START --> CLIN[[Clinical Presentation]]:::group
    CLIN --> COMP[complaints]:::field
    CLIN --> ECOG[ecog]:::field
    CLIN --> BIRADS[birads]:::field
    CLIN --> PRIM_DX[primary_diagnosis]:::field

    %% Diagnosis
    START --> DX[[Diagnosis]]:::group
    DX --> CODE[code]:::field
    DX --> LAT{laterality<br/>left/right/bilateral}:::decision
    DX --> HIST[histology]:::field
    DX --> GRD{grade<br/>I/II/III}:::decision
    DX --> STG{stage<br/>IA/IB/IIA}:::decision

    %% Tumor Characteristics
    START --> TUMOR[[Tumor Characteristics]]:::group
    TUMOR --> PSITE[primary_site]:::field
    TUMOR --> LOC[location]:::field
    TUMOR --> TSITE[tumor_site]:::field
    TUMOR --> SIZE[size_cm]:::field
    TUMOR --> DIM[dimensions_cm]:::field
    TUMOR --> PSITE1[pathological_tumor_site]:::field
    TUMOR --> PSITE2[pathological_tumor_site_2]:::field
    TUMOR --> PSIZE[pathological_tumor_size_cm]:::field
    TUMOR --> FOC[focality]:::field
    TUMOR --> DCIS{dcis_present<br/>True/False}:::decision
    TUMOR --> LCIS{lcis_present<br/>True/False}:::decision
    TUMOR --> NEC[necrosis_present]:::field
    TUMOR --> MIC[microcalcification_present]:::field
    TUMOR --> ADD[additional_tumors]:::field

    %% Biomarkers
    START --> BIO[[Biomarkers]]:::group
    BIO --> ER{er<br/>positive/negative}:::decision
    BIO --> PR{pr<br/>positive/negative}:::decision
    BIO --> HER2{her2<br/>pos/neg/equivocal}:::decision
    BIO --> KI67[ki67_percentage]:::field
    BIO --> MBRS[modified_bloom_richardson_score]:::field
    BIO --> MRBS[mrbs]:::field
    BIO --> CGRADE[cancer_grade]:::field
    BIO --> IHCNEG[ihc_negative]:::field

    %% TNM Staging
    START --> TNM[[TNM Staging]]:::group
    TNM --> CTNM[clinical_tnm]:::field
    TNM --> PTNM[pathological_tnm]:::field
    TNM --> T[t]:::field
    TNM --> N[n]:::field
    TNM --> M[m]:::field
    TNM --> PSTAGE[pathological_prognostic_stage]:::field
    TNM --> PTNMSTAGE[pathological_prognostic_tnm_stage]:::field

    %% Pathology Details
    START --> PATH[[Pathology Details]]:::group
    PATH --> DXMETH[diagnosis_method]:::field
    PATH --> DXBY[diagnosis_made_by]:::field
    PATH --> MAL[malignant_disease]:::field
    PATH --> MARG{margins<br/>neg/pos/close}:::decision
    PATH --> MARGD[margin_distance_mm]:::field
    PATH --> FMARG[final_margins_surgery]:::field
    PATH --> LVI_D{lvi<br/>True/False}:::decision
    PATH --> EXTRA[extranodal_extension]:::field
    PATH --> SKIN[skin_involvement]:::field
    PATH --> NIP[nipple_involvement]:::field
    PATH --> MUSC[muscle_involvement]:::field
    PATH --> SKEL[skeletal_muscle_involvement]:::field
    PATH --> CALC[microcalcification]:::field
    PATH --> HER2CN[her2_neu_average_copy_number]:::field

    %% Lymph Nodes
    PATH --> LN[[Lymph Nodes]]:::group
    LN --> LNPOS[lymph_nodes_positive]:::field
    LN --> LNRES[lymph_nodes_resected]:::field
    LN --> LNLOC[lymph_node_location]:::field
    LN --> REGPOS[number_of_pathological_regional_lymph_nodes_positive]:::field
    LN --> REGRES[number_of_pathological_regional_lymph_nodes_resected]:::field
    LN --> LEFTSEN[number_of_pathological_left_sentinel_lymph_nodes_positive_resected]:::field
    LN --> REGSIZE[pathological_regional_lymph_nodes_size_cm]:::field
    LN --> RAXSIZE[pathological_right_axillary_lymph_node_size_cm]:::field
    LN --> RAXPOS[pathological_right_axillary_lymph_nodes_positive]:::field
    LN --> RAXRES[pathological_right_axillary_lymph_nodes_resected]:::field
    LN --> RAXSENPOS[pathological_right_axillary_sentinel_lymph_nodes_positive]:::field
    LN --> RAXSENRES[pathological_right_axillary_sentinel_lymph_nodes_resected]:::field

    %% Genetic Testing
    START --> GEN[[Genetic Testing]]:::group
    GEN --> PANEL[panel_name]:::field
    GEN --> BRCA1{brca1<br/>neg/pos}:::decision
    GEN --> BRCA2{brca2<br/>neg/pos}:::decision
    GEN --> TP53[tp53]:::field
    GEN --> CHEK2[chek2]:::field
    GEN --> PALB2[palb2]:::field
    GEN --> OTHER[other_genes]:::field
    GEN --> OSCORE[oncotype_dx_score]:::field
    GEN --> ORISK{oncotype_dx_risk<br/>low/int/high}:::decision
    GEN --> OBENEFIT[oncotype_dx_chemotherapy_benefit_percentage]:::field
    GEN --> ORECUR[oncotype_dx_recurrence_risk_9yr_with_hormone_therapy_alone]:::field

    %% Patient History
    START --> HIST_G[[Patient History]]:::group

    %% Family History
    HIST_G --> FAM[[Family History]]:::group
    FAM --> CANHX[cancer_history]:::field
    FAM --> FDBC[first_degree_breast_cancer]:::field

    %% Reproductive History
    HIST_G --> REPRO[[Reproductive History]]:::group
    REPRO --> MENO[menopausal_status]:::field
    REPRO --> GRAV[gravida]:::field
    REPRO --> PARA[para]:::field
    REPRO --> MENARCHE[age_at_menarche]:::field
    REPRO --> FIRSTPREG[age_at_first_pregnancy]:::field
    REPRO --> OCP[oral_contraceptive_use]:::field
    REPRO --> HRT[hrt_use]:::field

    %% Social History
    HIST_G --> SOC[[Social History]]:::group
    SOC --> SMOKE[smoking]:::field
    SOC --> ALC[alcohol]:::field
    SOC --> ALCUNIT[alcohol_units_per_week]:::field
    SOC --> DRUG[drug_use]:::field

    %% Medical History
    HIST_G --> MED[[Medical History]]:::group
    MED --> PMH[past_medical]:::field
    MED --> PSH[past_surgical]:::field
    MED --> PRIORCA[prior_history_of_cancer]:::field

    %% Laboratory
    START --> LAB[[Laboratory]]:::group
    LAB --> CBC[cbc]:::field
    LAB --> CHEM[chem_7]:::field
    LAB --> LFT[lft]:::field
    LAB --> RFT[rft]:::field
    LAB --> EF[ef_percentage]:::field
    LAB --> HGB[hemoglobin]:::field

    %% Treatment
    START --> TX[[Treatment]]:::group
    TX --> SURGINT[surgery_intent_timing]:::field
    TX --> INTENT[intent_timing]:::field
    TX --> SURGNAME[surgery_name]:::field
    TX --> SURGDATE[surgery_date]:::field
    TX --> REGIMEN[therapy_regimen]:::field
    TX --> TXSTART[treatment_start_date]:::field
    TX --> TXEND[treatment_end_date]:::field

    %% Styling
    classDef root fill:#E1F5FF,stroke:#01579B,stroke-width:3px,color:#000
    classDef group fill:#FFF9C4,stroke:#F57F17,stroke-width:2px,color:#000
    classDef decision fill:#FFCDD2,stroke:#C62828,stroke-width:2px,color:#000
    classDef field fill:#C8E6C9,stroke:#2E7D32,stroke-width:1px,color:#000
```