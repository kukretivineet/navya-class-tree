# NAV_23 Breast Cancer - Tree Summary

## High-Level Structure

This diagram shows the main categories and their key decision points.

```mermaid
graph TB
    START([Breast Cancer Patient])

    START --> DEMOGRAPHICS[[Demographics]]
    START --> CLINICAL_PRESENTATION[[Clinical Presentation]]
    START --> DIAGNOSIS[[Diagnosis]]
    START --> TUMOR_CHARACTERISTICS[[Tumor Characteristics]]
    START --> BIOMARKERS[[Biomarkers]]
    START --> TNM_STAGING[[TNM Staging]]
    START --> PATHOLOGY_DETAILS[[Pathology Details]]
    START --> GENETIC_TESTING[[Genetic Testing]]
    START --> PATIENT_HISTORY[[Patient History]]
    START --> LABORATORY[[Laboratory]]
    START --> TREATMENT[[Treatment]]
    DEMOGRAPHICS -.-> DEMOGRAPHICS_NOTE["2 fields"]
    CLINICAL_PRESENTATION -.-> CLINICAL_PRESENTATION_NOTE["4 fields"]
    DIAGNOSIS -.-> DIAGNOSIS_NOTE["5 fields<br/>Key decisions: laterality, grade, stage"]
    TUMOR_CHARACTERISTICS -.-> TUMOR_CHARACTERISTICS_NOTE["14 fields<br/>Key decisions: dcis_present, lcis_present"]
    BIOMARKERS -.-> BIOMARKERS_NOTE["8 fields<br/>Key decisions: er, pr, her2"]
    TNM_STAGING -.-> TNM_STAGING_NOTE["7 fields"]
    PATHOLOGY_DETAILS -.-> PATHOLOGY_DETAILS_NOTE["26 fields<br/>Key decisions: margins, lvi"]
    GENETIC_TESTING -.-> GENETIC_TESTING_NOTE["11 fields<br/>Key decisions: brca1, brca2, oncotype_dx_risk"]
    PATIENT_HISTORY -.-> PATIENT_HISTORY_NOTE["16 fields"]
    LABORATORY -.-> LABORATORY_NOTE["6 fields"]
    TREATMENT -.-> TREATMENT_NOTE["7 fields"]

    %% Styling
    classDef groupStyle fill:#FFF9C4,stroke:#F57F17,stroke-width:2px
```