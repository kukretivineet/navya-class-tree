# Class Verification Decision Trees

## Purpose
These are **minimal verification trees** for each class.

### How to Use:
1. A patient is manually tagged with a class (e.g., NAV_1)
2. Use the corresponding tree to VERIFY if the patient matches the criteria
3. Each tree only includes ESSENTIAL discriminating features
4. Unnecessary branches are removed for simplicity

---


## NAV_1

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_1]
    Start --> End[Verification: DEFAULT CLASS]
```

## NAV_3

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_3]
    Start --> Check1{Prior Surgery #1?}
    Check1 -->|None| Pass1[✓ Step 1: 100%]
    Check1 -->|Other| Fail1[✗ Does not match NAV_3]
    Pass1 --> Check2{Estrogen Receptors ER - Status?}
    Check2 -->|Negative| Pass2[✓ Step 2: 100%]
    Check2 -->|Other| Fail2[✗ Does not match NAV_3]
    Pass2 --> End[✓ VERIFIED as NAV_3]
```

## NAV_5

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_5]
    Start --> End[Verification: DEFAULT CLASS]
```

## NAV_7

```mermaid
flowchart TD
    Start["Patient Tagged as NAV_7"]
    Start --> Check1{"Ipsilateral - Mass Character On US?"}
    Check1 -->|"2.2x1.7x1.6 cm Rt breast upper"| Pass1["Step 1: 100%"]
    Check1 -->|"Other"| Fail1["Does not match NAV_7"]
    Pass1 --> Check2{"Diagnosis Made By?"}
    Check2 -->|"Genetic Testing"| Pass2["Step 2: 100%"]
    Check2 -->|"Other"| Fail2["Does not match NAV_7"]
    Pass2 --> Check3{"Lymphovascular Invasion?"}
    Check3 -->|"Positive Extensive"| Pass3["Step 3: 100%"]
    Check3 -->|"Other"| Fail3["Does not match NAV_7"]
    Pass3 --> Check4{"Estrogen Receptors ER - Status?"}
    Check4 -->|"Low Positive"| Pass4["Step 4: 100%"]
    Check4 -->|"Other"| Fail4["Does not match NAV_7"]
    Pass4 --> Check5{"Estrogen Receptors ER - IHC?"}
    Check5 -->|"13 percent"| Pass5["Step 5: 100%"]
    Check5 -->|"Other"| Fail5["Does not match NAV_7"]
    Pass5 --> End["VERIFIED as NAV_7"]
```

## NAV_9

```mermaid
flowchart TD
    Start[Patient Tagged as NAV_9]
    Start --> Check1{Prior Surgery #1?}
    Check1 -->|None| Pass1[✓ Step 1: 75%]
    Check1 -->|Other| Fail1[✗ Does not match NAV_9]
    Pass1 --> End[✓ VERIFIED as NAV_9]
```