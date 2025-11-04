What To Do :
Main Goal: Transform messy Navya Survey data into a clean, structured knowledge graph for pathology facts.

Three Key Deliverables:

1. Master Set of Atomic Facts - Break down complex medical terms into standardized, granular facts
2. Knowledge Graph - Show relationships between medical concepts
3. Standardized Values - Map each survey to consistent fact values with dates

Key Challenges to Solve:

1. Break Down Complex Medical Terms

- Example: "Pathological Anatomic TNM Stage IA - T1c N0 M0"
- Split into: Stage=IA, T_component=T1c, N_component=N0, M_component=M0

2. Extract Facts from Narrative Text

- Pathology notes contain multiple embedded facts
- Example: "DCIS is cribriform with nuclear grade II" → Extract: Histology=DCIS, Pattern=Cribriform, Grade=II

3. Handle Data Inconsistencies

- Same fact appears in different key formats
- "Cancer Grade III" vs "Cancer Grade - Slide/Block Review I-II"

4. Create Standardized Relationships

- Build synonym mappings: Grade 1 = "well differentiated"
- Define correlations: Grade correlates with Ki67

5. Calculate Frequency Scores

- Track how often each fact appears across all surveys

Data Structure You're Working With:

- CSV with case_id and survey_data columns
- Each survey_data contains dictionaries with orig_key, cleaned_key, value, key_date

Expected Output:

A comprehensive pathology knowledge graph that can support medical decision-making and research by providing standardized, interconnected medical facts from the messy survey data.

Todos
☐ Extract atomic facts from Navya Survey data related to pathology
☐ Create knowledge graph representation of relationships among atomic facts
☐ Map survey values to standardized fact values with dates
☐ Handle complex pathology notes with embedded facts
☐ Standardize inconsistent key-value representations
☐ Calculate frequency scores for each extracted fact
