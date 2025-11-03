# NAV-23 Classification Decision Tree - Mermaid Diagram

## Flowchart Visualization

```mermaid
flowchart TD
    Start([New Patient]) --> Q1{Is this a<br/>Breast Cancer<br/>diagnosis?}

    Q1 -->|NO| R1[❌ REJECT:<br/>Not breast cancer]
    Q1 -->|YES| Q2{Is patient<br/>Female?}

    Q2 -->|NO| R2[❌ REJECT:<br/>Not female patient]
    Q2 -->|YES| Q3{ER Status<br/>= Positive?}

    Q3 -->|NO| R3[❌ REJECT:<br/>ER not positive]
    Q3 -->|YES| Q4{PR Status<br/>= Positive?}

    Q4 -->|NO| R4[❌ REJECT:<br/>PR not positive]
    Q4 -->|YES| Q5{HER2 Status<br/>= Negative?}

    Q5 -->|NO| R5[❌ REJECT:<br/>Not ER+/PR+/HER2-<br/>combination]
    Q5 -->|YES| Status1[✓ Receptor Status:<br/>ER+/PR+/HER2-]

    Status1 --> Q6{Surgery<br/>performed?}

    Q6 -->|NO| R6[❌ REJECT:<br/>No surgery<br/>Adjuvant requires<br/>prior surgery]
    Q6 -->|YES| Q7{Treatment timing<br/>= Adjuvant?}

    Q7 -->|NO - Neoadjuvant| R7[❌ REJECT:<br/>Neoadjuvant setting<br/>NAV_23 is adjuvant only]
    Q7 -->|NO - Other| R8[❌ REJECT:<br/>Not adjuvant setting]
    Q7 -->|YES| Status2[✓ Post-Surgery<br/>Adjuvant Setting]

    Status2 --> Q8{Therapy/Regimen<br/>= Docetaxel/<br/>Cyclophosphamide<br/>TC?}

    Q8 -->|NO - AC Regimen| R9[❌ REJECT:<br/>AC-based regimen<br/>not TC]
    Q8 -->|NO - Other Chemo| R10[❌ REJECT:<br/>Different chemo<br/>regimen]
    Q8 -->|NO - Endocrine Only| R11[❌ REJECT:<br/>No chemotherapy<br/>Endocrine only]
    Q8 -->|YES| Accept[✅ ACCEPT<br/><b>NAV_23</b><br/>Classification]

    Accept --> Summary["<b>NAV_23 Confirmed</b><br/>━━━━━━━━━━━━<br/>✓ ER+/PR+/HER2-<br/>✓ Post-surgery<br/>✓ Adjuvant setting<br/>✓ TC regimen"]

    style Start fill:#e1f5ff
    style Accept fill:#4caf50,color:#fff
    style Summary fill:#4caf50,color:#fff
    style R1 fill:#f44336,color:#fff
    style R2 fill:#f44336,color:#fff
    style R3 fill:#f44336,color:#fff
    style R4 fill:#f44336,color:#fff
    style R5 fill:#f44336,color:#fff
    style R6 fill:#f44336,color:#fff
    style R7 fill:#f44336,color:#fff
    style R8 fill:#f44336,color:#fff
    style R9 fill:#f44336,color:#fff
    style R10 fill:#f44336,color:#fff
    style R11 fill:#f44336,color:#fff
    style Status1 fill:#ffeb3b
    style Status2 fill:#ffeb3b
    style Q1 fill:#2196f3,color:#fff
    style Q2 fill:#2196f3,color:#fff
    style Q3 fill:#2196f3,color:#fff
    style Q4 fill:#2196f3,color:#fff
    style Q5 fill:#2196f3,color:#fff
    style Q6 fill:#2196f3,color:#fff
    style Q7 fill:#2196f3,color:#fff
    style Q8 fill:#ff9800,color:#fff
```

## Simplified Decision Path

```mermaid
graph LR
    A[Patient] --> B[Breast Cancer?]
    B --> C[Female?]
    C --> D[ER+?]
    D --> E[PR+?]
    E --> F[HER2-?]
    F --> G[Surgery Done?]
    G --> H[Adjuvant?]
    H --> I[TC Regimen?]
    I --> J[✅ NAV_23]

    style J fill:#4caf50,color:#fff
    style A fill:#e1f5ff
```

## Key Fields Extraction Flow

```mermaid
flowchart LR
    subgraph Critical["🔴 Critical Fields (ALL Required)"]
        direction TB
        F1["1. Therapy/Regimen<br/>Contains TC"]
        F2["2. ER Status<br/>= Positive"]
        F3["3. PR Status<br/>= Positive"]
        F4["4. HER2 Status<br/>= Negative"]
        F5["5. Intent-Timing<br/>= Adjuvant"]
        F6["6. Surgery Name<br/>Not Null"]
    end

    subgraph Supporting["🟡 Supporting Fields"]
        direction TB
        S1["Cancer Grade<br/>Typically II"]
        S2["Stage<br/>IA-IIIC"]
        S3["Oncotype Dx<br/>0-37 range"]
        S4["Age<br/>55-73 years"]
    end

    Patient[Patient Record] --> Critical
    Patient --> Supporting
    Critical --> Decision{All Critical<br/>Fields Match?}
    Decision -->|YES| Accept[✅ NAV_23]
    Decision -->|NO| Reject[❌ Not NAV_23]
    Supporting --> Confidence[Confidence Score]

    style Accept fill:#4caf50,color:#fff
    style Reject fill:#f44336,color:#fff
    style Critical fill:#ffebee
    style Supporting fill:#fff9c4
    style Patient fill:#e1f5ff
```

## Receptor Status Check (Critical Step)

```mermaid
flowchart TD
    Start([Check Receptor Status]) --> ER{ER Status?}

    ER -->|Positive| CheckPR[✓ ER Positive]
    ER -->|Negative| Reject1[❌ ER Negative<br/>Check for Triple Negative]
    ER -->|Unknown| Reject2[❌ ER Status Missing]

    CheckPR --> PR{PR Status?}
    PR -->|Positive| CheckHER2[✓ PR Positive]
    PR -->|Negative| Reject3[❌ PR Negative]
    PR -->|Unknown| Reject4[❌ PR Status Missing]

    CheckHER2 --> HER2{HER2 Status?}
    HER2 -->|Negative| Success[✅ ER+/PR+/HER2-<br/>Correct Combination]
    HER2 -->|Positive| Reject5[❌ HER2 Positive<br/>Different Class]
    HER2 -->|IHC 2+ with<br/>FISH Negative| Success
    HER2 -->|Unknown| Reject6[❌ HER2 Status Missing]

    Success --> Continue[Continue to<br/>Next Verification Step]

    style Success fill:#4caf50,color:#fff
    style Continue fill:#4caf50,color:#fff
    style Reject1 fill:#f44336,color:#fff
    style Reject2 fill:#f44336,color:#fff
    style Reject3 fill:#f44336,color:#fff
    style Reject4 fill:#f44336,color:#fff
    style Reject5 fill:#f44336,color:#fff
    style Reject6 fill:#f44336,color:#fff
    style Start fill:#e1f5ff
    style CheckPR fill:#ffeb3b
    style CheckHER2 fill:#ffeb3b
```

## Treatment Regimen Identification (STRONGEST Identifier)

```mermaid
flowchart TD
    Start([Check Treatment Regimen]) --> Primary{Check Primary Field:<br/>Therapy/Regimen}

    Primary -->|Contains<br/>"Docetaxel/Cyclophosphamide"| Match1[✅ TC Regimen Found]
    Primary -->|Contains "TC"| Match2[✅ TC Regimen Found]
    Primary -->|Empty/Null| Fallback[Check Fallback Fields]
    Primary -->|Contains "AC"| Reject1[❌ AC Regimen<br/>Not TC]
    Primary -->|Contains "Paclitaxel"| Reject2[❌ Paclitaxel-based<br/>Not TC]
    Primary -->|Contains "TAC"| Reject3[❌ TAC Regimen<br/>Not TC]
    Primary -->|Endocrine Only| Reject4[❌ No Chemotherapy]

    Fallback --> Plan{Check:<br/>Current Plan /<br/>Clinical Note}
    Plan -->|Mentions<br/>"docetaxel and<br/>cyclophosphamide"| Match3[✅ TC Mentioned<br/>Medium Confidence]
    Plan -->|No TC mention| Reject5[❌ No TC Regimen]

    Match1 --> Verify[Verify Adjuvant Timing]
    Match2 --> Verify
    Match3 --> Verify

    Verify --> Timing{Intent-Timing<br/>= Adjuvant?}
    Timing -->|YES| Final[✅ Adjuvant TC<br/>NAV_23 Match]
    Timing -->|NO - Neoadjuvant| Reject6[❌ Neoadjuvant TC<br/>Different Class]

    style Final fill:#4caf50,color:#fff
    style Match1 fill:#4caf50,color:#fff
    style Match2 fill:#4caf50,color:#fff
    style Match3 fill:#8bc34a,color:#fff
    style Reject1 fill:#f44336,color:#fff
    style Reject2 fill:#f44336,color:#fff
    style Reject3 fill:#f44336,color:#fff
    style Reject4 fill:#f44336,color:#fff
    style Reject5 fill:#f44336,color:#fff
    style Reject6 fill:#f44336,color:#fff
    style Start fill:#e1f5ff
    style Fallback fill:#ffeb3b
```

## Field Priority and Confidence Scoring

```mermaid
flowchart LR
    subgraph Priority1["Priority 1: Primary Identifiers"]
        P1A["Therapy/Regimen<br/>Weight: 30%"]
        P1B["ER/PR/HER2 Status<br/>Weight: 30%"]
    end

    subgraph Priority2["Priority 2: Context"]
        P2A["Intent-Timing<br/>Weight: 20%"]
        P2B["Surgery Name<br/>Weight: 15%"]
    end

    subgraph Priority3["Priority 3: Confirmation"]
        P3A["Diagnosis<br/>Weight: 3%"]
        P3B["Gender<br/>Weight: 2%"]
    end

    Input[Patient Data] --> Priority1
    Input --> Priority2
    Input --> Priority3

    Priority1 --> Calc[Calculate<br/>Confidence Score]
    Priority2 --> Calc
    Priority3 --> Calc

    Calc --> High{Score ≥ 95%?}
    High -->|YES| C1[High Confidence<br/>NAV_23]
    High -->|NO| Medium{Score ≥ 75%?}
    Medium -->|YES| C2[Medium Confidence<br/>Review Needed]
    Medium -->|NO| Low{Score ≥ 50%?}
    Low -->|YES| C3[Low Confidence<br/>Manual Review]
    Low -->|NO| C4[Reject<br/>Not NAV_23]

    style C1 fill:#4caf50,color:#fff
    style C2 fill:#ff9800,color:#fff
    style C3 fill:#ff5722,color:#fff
    style C4 fill:#f44336,color:#fff
    style Priority1 fill:#e8f5e9
    style Priority2 fill:#fff9c4
    style Priority3 fill:#e1f5ff
```

## Common Classification Paths

```mermaid
graph TD
    Start([Patient Record]) --> Path{Initial Assessment}

    Path -->|Path 1| P1A[Early Stage IA<br/>ER+/PR+/HER2-]
    Path -->|Path 2| P2A[Stage IIA<br/>ER+/PR+/HER2-]
    Path -->|Path 3| P3A[Stage IIIC<br/>ER+/PR+/HER2-<br/>Node Positive]
    Path -->|Path 4| P4A[Bilateral<br/>ER+/PR+/HER2-]

    P1A --> P1B[Post-Lumpectomy<br/>or Mastectomy]
    P2A --> P2B[Post-Mastectomy<br/>Node Positive]
    P3A --> P3B[Post-Mastectomy<br/>High Node Burden]
    P4A --> P4B[Post-Bilateral<br/>Mastectomy]

    P1B --> Check1{Oncotype 26-30?<br/>TC Planned?}
    P2B --> Check2{Node Positive<br/>TC Planned?}
    P3B --> Check3{N3a Disease<br/>TC Planned?}
    P4B --> Check4{Low Oncotype<br/>TC Still Given?}

    Check1 -->|YES| NAV23_1[✅ NAV_23<br/>Example: Patient 73968]
    Check2 -->|YES| NAV23_2[✅ NAV_23<br/>Example: Patient 59325]
    Check3 -->|YES| NAV23_3[✅ NAV_23<br/>Example: Patient 60972]
    Check4 -->|YES| NAV23_4[✅ NAV_23<br/>Example: Patient 62305]

    style NAV23_1 fill:#4caf50,color:#fff
    style NAV23_2 fill:#4caf50,color:#fff
    style NAV23_3 fill:#4caf50,color:#fff
    style NAV23_4 fill:#4caf50,color:#fff
    style Start fill:#e1f5ff
```

## Usage Instructions

1. **Copy the Mermaid code** from any section above
2. **Paste into a Mermaid viewer**:
   - GitHub (supports Mermaid in markdown)
   - Mermaid Live Editor: https://mermaid.live/
   - VS Code with Mermaid extension
   - Notion, Confluence, or other tools with Mermaid support

3. **Choose the diagram** based on your needs:
   - **Main Flowchart**: Complete decision tree with all paths
   - **Simplified Path**: Quick overview of decision sequence
   - **Key Fields Flow**: Shows which fields to extract
   - **Receptor Status Check**: Detailed ER/PR/HER2 verification
   - **Treatment Regimen**: How to identify TC regimen
   - **Confidence Scoring**: How to assess classification confidence
   - **Common Paths**: Real-world patient classification scenarios
