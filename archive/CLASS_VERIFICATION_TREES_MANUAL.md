# Class Verification Decision Trees
## Minimal Verification Trees for NAV_1 through NAV_9

### Purpose
These are **minimal verification trees** for each class. They answer: "Does this patient actually belong to the class they were tagged with?"

### How to Use
1. A patient is **manually tagged** with a class (e.g., "This patient is NAV_3")
2. Use the corresponding tree below to **VERIFY** if the patient matches the criteria
3. Each tree only checks **ESSENTIAL** features - unnecessary branches removed
4. If all checks pass → ✓ Verified
5. If any check fails → ✗ Patient doesn't match this class

---

## NAV_1: Triple Negative, Left-Sided

**Patient Count:** 6
**Key Insight:** Left-sided triple-negative breast cancer

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_1]
    Start --> Check1{HER2 Status?}
    Check1 -->|Negative| Step1[✓ HER2- 83%]
    Check1 -->|Positive/Other| Fail1[✗ Not NAV_1]

    Step1 --> Check2{ER Status?}
    Check2 -->|Negative| Step2[✓ ER- implied]
    Check2 -->|Positive/Other| Fail2[✗ Not NAV_1]

    Step2 --> Check3{Laterality?}
    Check3 -->|Left| Step3[✓ Left-sided 83%]
    Check3 -->|Right/Bilateral| Fail3[✗ Not NAV_1]

    Step3 --> End[✓ VERIFIED as NAV_1]
```

**Verification Checklist:**
- [ ] HER2 NEU Receptors Status = **Negative** (83%)
- [ ] Estrogen Receptors ER Status = **Negative** (implied for Triple Negative)
- [ ] Breast Cancer Laterality = **Left** (83%)

**Pattern:** Left-sided Triple Negative (ER-/PR-/HER2-) breast cancer

---

## NAV_3: Triple Negative, Right-Sided, Early Stage

**Patient Count:** 3
**Key Insight:** Right-sided triple-negative EARLY breast cancer

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_3]
    Start --> Check1{Current Diagnosis?}
    Check1 -->|Early Breast Cancer| Step1[✓ Early Stage 100%]
    Check1 -->|Metastatic/Locally Advanced| Fail1[✗ Not NAV_3]

    Step1 --> Check2{ER Status?}
    Check2 -->|Negative| Step2[✓ ER- 100%]
    Check2 -->|Positive| Fail2[✗ Not NAV_3]

    Step2 --> Check3{HER2 Status?}
    Check3 -->|Negative| Step3[✓ HER2- 100%]
    Check3 -->|Positive| Fail3[✗ Not NAV_3]

    Step3 --> Check4{Laterality?}
    Check4 -->|Right| Step4[✓ Right-sided 100%]
    Check4 -->|Left/Bilateral| Fail4[✗ Not NAV_3]

    Step4 --> Check5{Lymphovascular Invasion?}
    Check5 -->|Negative| Step5[✓ LVI- 100%]
    Check5 -->|Positive| Fail5[✗ Not NAV_3]

    Step5 --> End[✓ VERIFIED as NAV_3]
```

**Verification Checklist:**
- [ ] Current Diagnosis = **Early Breast Cancer** (100%)
- [ ] Estrogen Receptors ER Status = **Negative** (100%)
- [ ] HER2 NEU Receptors Status = **Negative** (100%)
- [ ] Breast Cancer Laterality = **Right** (100%)
- [ ] Lymphovascular Invasion = **Negative** (100%)

**Pattern:** Right-sided Triple Negative (ER-/PR-/HER2-) Early breast cancer without lymphovascular invasion

---

## NAV_5: Default/Catch-All Class

**Patient Count:** 40 (LARGEST CLASS)
**Key Insight:** Heterogeneous group with no specific discriminating pattern

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_5]
    Start --> Check1{Matches any other specific class?}
    Check1 -->|No specific pattern| Step1[✓ Default category]
    Check1 -->|Matches NAV_1/3/7/9/etc| Fail1[✗ Belongs to other class]

    Step1 --> Check2{Gender?}
    Check2 -->|Female| Step2[✓ Female 98%]
    Check2 -->|Male| Note[Note: Only 2% male]

    Step2 --> End[✓ VERIFIED as NAV_5]
    Note --> End
```

**Verification Checklist:**
- [ ] Does **NOT** match specific criteria of other classes
- [ ] Gender = **Female** (98% - but not exclusive)

**Pattern:** This is a **CATCH-ALL / DEFAULT** category for patients who don't fit specific patterns of other classes

---

## NAV_7: Locally Advanced, High Grade

**Patient Count:** 1 (EDGE CASE)
**Key Insight:** Locally advanced breast cancer, Stage IIB, Grade III

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_7]
    Start --> Check1{Current Diagnosis?}
    Check1 -->|Locally Advanced| Step1[✓ Locally Advanced 100%]
    Check1 -->|Early/Metastatic| Fail1[✗ Not NAV_7]

    Step1 --> Check2{TNM Stage?}
    Check2 -->|Stage IIB T2 N1 M0| Step2[✓ Stage IIB 100%]
    Check2 -->|Other stages| Fail2[✗ Not NAV_7]

    Step2 --> Check3{Cancer Grade?}
    Check3 -->|Grade III| Step3[✓ Grade III 100%]
    Check3 -->|Grade I/II| Fail3[✗ Not NAV_7]

    Step3 --> Check4{ER Status?}
    Check4 -->|Low Positive| Step4[✓ ER Low+ 100%]
    Check4 -->|Negative/High Positive| Fail4[✗ Not NAV_7]

    Step4 --> Check5{PR Status?}
    Check5 -->|Low Positive| Step5[✓ PR Low+ 100%]
    Check5 -->|Negative/Other| Fail5[✗ Not NAV_7]

    Step5 --> Check6{HER2 Status?}
    Check6 -->|Negative| Step6[✓ HER2- 100%]
    Check6 -->|Positive| Fail6[✗ Not NAV_7]

    Step6 --> End[✓ VERIFIED as NAV_7]
```

**Verification Checklist:**
- [ ] Current Diagnosis = **Locally Advanced Breast Cancer** (100%)
- [ ] Clinical TNM Stage = **Stage IIB (T2 N1 M0)** (100%)
- [ ] Cancer Grade = **III** (100%)
- [ ] Estrogen Receptors ER Status = **Low Positive** (100%)
- [ ] Progesterone Receptors PR Status = **Low Positive** (100%)
- [ ] HER2 NEU Receptors Status = **Negative** (100%)
- [ ] Menopausal Status = **Postmenopausal** (100%)

**Pattern:** Postmenopausal, Locally Advanced Stage IIB, Grade III, ER Low+/PR Low+/HER2- (Low Hormone Receptor)

---

## NAV_9: Hormone Receptor Positive (ER+/PR+/HER2-)

**Patient Count:** 8
**Key Insight:** Luminal subtype (ER+ and/or PR+, HER2-)

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_9]
    Start --> Check1{ER Status?}
    Check1 -->|Positive| Step1[✓ ER+ 88%]
    Check1 -->|Negative| Fail1[✗ Not NAV_9]

    Step1 --> Check2{PR Status?}
    Check2 -->|Positive| Step2[✓ PR+ 75%]
    Check2 -->|Negative| Note1[Note: Some NAV_9 may be PR-]

    Step2 --> Check3{HER2 Status?}
    Check3 -->|Negative| Step3[✓ HER2- 75%]
    Check3 -->|Positive| Fail3[✗ Not NAV_9]

    Note1 --> Check3

    Step3 --> Check4{Prior Surgery?}
    Check4 -->|None| Step4[✓ Treatment-naive 75%]
    Check4 -->|Has prior surgery| Note2[Note: Some NAV_9 may have prior surgery]

    Step4 --> End[✓ VERIFIED as NAV_9]
    Note2 --> End
```

**Verification Checklist:**
- [ ] Estrogen Receptors ER Status = **Positive** (88%)
- [ ] Progesterone Receptors PR Status = **Positive** (75% - some may be negative)
- [ ] HER2 NEU Receptors Status = **Negative** (75%)
- [ ] Prior Surgery #1 = **None** (75% - treatment-naive preferred)

**Pattern:** Hormone Receptor Positive (primarily ER+/PR+/HER2-), Luminal subtype

---

## Summary Comparison Table

| Class | Key Pattern | Primary Discriminator | Stage | Receptor Status |
|-------|-------------|----------------------|-------|-----------------|
| **NAV_1** | Left-sided Triple Negative | Laterality = Left | Mixed | ER-/PR-/HER2- |
| **NAV_3** | Right-sided Triple Negative Early | Laterality = Right + Early | Early | ER-/PR-/HER2- |
| **NAV_5** | Default/Catch-All | No specific pattern | Mixed | Mixed |
| **NAV_7** | Locally Advanced High Grade | Stage IIB + Grade III | Locally Advanced | ER Low+/PR Low+/HER2- |
| **NAV_9** | Hormone Receptor Positive | ER+ and/or PR+ | Mixed | ER+/PR+/HER2- |

---

## Decision Flow: Which Tree to Use?

```mermaid
flowchart TD
    Start[Patient Manually Tagged]
    Start --> Q1{What class was assigned?}

    Q1 -->|NAV_1| Tree1[Use NAV_1 Tree<br/>Check: HER2-, ER-, Left]
    Q1 -->|NAV_3| Tree3[Use NAV_3 Tree<br/>Check: ER-, HER2-, Early, Right, LVI-]
    Q1 -->|NAV_5| Tree5[Use NAV_5 Tree<br/>Check: Doesn't match others]
    Q1 -->|NAV_7| Tree7[Use NAV_7 Tree<br/>Check: Locally Advanced, Stage IIB, Grade III]
    Q1 -->|NAV_9| Tree9[Use NAV_9 Tree<br/>Check: ER+, PR+, HER2-]

    Tree1 --> Verify[Run Verification Checklist]
    Tree3 --> Verify
    Tree5 --> Verify
    Tree7 --> Verify
    Tree9 --> Verify

    Verify --> Result{All checks pass?}
    Result -->|Yes| Pass[✓ Classification Verified]
    Result -->|No| Fail[✗ Reclassification Needed]
```

---

## Usage Example

### Example 1: Verifying a NAV_3 Patient

**Patient Info:**
- Patient ID: 59803
- Manual Tag: NAV_3

**Run NAV_3 Verification Tree:**
1. Current Diagnosis? → **Early Breast Cancer** ✓
2. ER Status? → **Negative** ✓
3. HER2 Status? → **Negative** ✓
4. Laterality? → **Right** ✓
5. Lymphovascular Invasion? → **Negative** ✓

**Result:** ✓ VERIFIED as NAV_3 (all checks passed)

---

### Example 2: Verifying a NAV_9 Patient

**Patient Info:**
- Patient ID: 57687
- Manual Tag: NAV_9

**Run NAV_9 Verification Tree:**
1. ER Status? → **Positive** ✓
2. PR Status? → **Positive** ✓
3. HER2 Status? → **Negative** ✓
4. Prior Surgery? → **None** ✓

**Result:** ✓ VERIFIED as NAV_9 (all checks passed)

---

### Example 3: Failed Verification

**Patient Info:**
- Patient ID: Unknown
- Manual Tag: NAV_1

**Run NAV_1 Verification Tree:**
1. HER2 Status? → **Positive** ✗ STOP

**Result:** ✗ Patient does NOT match NAV_1 criteria (HER2 should be Negative)
→ **Reclassification needed** - May belong to NAV_21 or NAV_29 (HER2+ classes)

---

## Notes

1. **NAV_1 vs NAV_3**: Both are Triple Negative (ER-/PR-/HER2-), but differ by:
   - NAV_1: **Left-sided**
   - NAV_3: **Right-sided + Early stage + No LVI**

2. **NAV_5**: This is a **catch-all** class. Only use when patient doesn't fit any other specific pattern.

3. **NAV_7**: Only 1 patient - this is a very specific edge case. Unlikely to see more patients matching this exact profile.

4. **NAV_9**: General hormone receptor positive class. Patients with ER+ and/or PR+, HER2-.

5. **Simplified from flow.png**: The original flow has many branches. These verification trees only include branches that lead to the TARGET class, removing all other paths.

---

*Generated from comprehensive multi-approach analysis*
*Based on 130 patients across 19 classes*
