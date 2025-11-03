# NAV_23 Breast Cancer - Decision Points

## All Decision Points and Their Branches

This diagram shows all fields that create branches in the classification logic.

```mermaid
graph TB
    START([Breast Cancer Patient])

    START --> LATERALITY{laterality}
    LATERALITY -->|left| LATERALITY_LEFT[laterality=left]
    LATERALITY -->|right| LATERALITY_RIGHT[laterality=right]
    LATERALITY -->|bilateral| LATERALITY_BILATERAL[laterality=bilateral]
    START --> GRADE{grade}
    GRADE -->|I| GRADE_I[grade=I]
    GRADE -->|II| GRADE_II[grade=II]
    GRADE -->|III| GRADE_III[grade=III]
    START --> STAGE{stage}
    STAGE -->|IA| STAGE_IA[stage=IA]
    STAGE -->|IB| STAGE_IB[stage=IB]
    STAGE -->|IIA| STAGE_IIA[stage=IIA]
    STAGE -->|IIB| STAGE_IIB[stage=IIB]
    STAGE -->|IIIA| STAGE_IIIA[stage=IIIA]
    STAGE -->|IIIB| STAGE_IIIB[stage=IIIB]
    STAGE -->|IIIC| STAGE_IIIC[stage=IIIC]
    STAGE -->|IV| STAGE_IV[stage=IV]
    START --> DCIS_PRESENT{dcis_present}
    DCIS_PRESENT -->|True| DCIS_PRESENT_TRUE[dcis_present=True]
    DCIS_PRESENT -->|False| DCIS_PRESENT_FALSE[dcis_present=False]
    START --> LCIS_PRESENT{lcis_present}
    LCIS_PRESENT -->|True| LCIS_PRESENT_TRUE[lcis_present=True]
    LCIS_PRESENT -->|False| LCIS_PRESENT_FALSE[lcis_present=False]
    START --> ER{er}
    ER -->|positive| ER_POSITIVE[er=positive]
    ER -->|negative| ER_NEGATIVE[er=negative]
    START --> PR{pr}
    PR -->|positive| PR_POSITIVE[pr=positive]
    PR -->|negative| PR_NEGATIVE[pr=negative]
    START --> HER2{her2}
    HER2 -->|positive| HER2_POSITIVE[her2=positive]
    HER2 -->|negative| HER2_NEGATIVE[her2=negative]
    HER2 -->|equivocal| HER2_EQUIVOCAL[her2=equivocal]
    START --> MARGINS{margins}
    MARGINS -->|negative| MARGINS_NEGATIVE[margins=negative]
    MARGINS -->|positive| MARGINS_POSITIVE[margins=positive]
    MARGINS -->|close| MARGINS_CLOSE[margins=close]
    START --> LVI{lvi}
    LVI -->|True| LVI_TRUE[lvi=True]
    LVI -->|False| LVI_FALSE[lvi=False]
    START --> BRCA1{brca1}
    BRCA1 -->|negative| BRCA1_NEGATIVE[brca1=negative]
    BRCA1 -->|positive| BRCA1_POSITIVE[brca1=positive]
    START --> BRCA2{brca2}
    BRCA2 -->|negative| BRCA2_NEGATIVE[brca2=negative]
    BRCA2 -->|positive| BRCA2_POSITIVE[brca2=positive]
    START --> ONCOTYPE_DX_RISK{oncotype_dx_risk}
    ONCOTYPE_DX_RISK -->|low| ONCOTYPE_DX_RISK_LOW[oncotype_dx_risk=low]
    ONCOTYPE_DX_RISK -->|intermediate| ONCOTYPE_DX_RISK_INTERMEDIATE[oncotype_dx_risk=intermediate]
    ONCOTYPE_DX_RISK -->|high| ONCOTYPE_DX_RISK_HIGH[oncotype_dx_risk=high]

    %% Styling
    classDef decision fill:#FFCDD2,stroke:#C62828,stroke-width:2px
```