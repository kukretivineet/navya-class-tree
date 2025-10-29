import json
from collections import defaultdict

# Load caseid_classes.json
with open('src/data/caseid_classes.json', 'r') as f:
    caseid_classes = json.load(f)

# Load classified_patient_records.json to get diagnosis info
with open('src/data/processed_patients/classified_patient_records.json', 'r') as f:
    patient_records = json.load(f)

# Create a mapping from case_id to diagnosis
case_diagnosis_map = {}
for patient in patient_records:
    # Extract case_id from nested structure
    case_id = None
    if 'patient_data' in patient:
        case_id = patient['patient_data'].get('case_id')
    
    # Extract diagnosis from nested structure
    diagnosis = 'N/A'
    try:
        if 'patient_data' in patient and 'medical_data' in patient['patient_data']:
            med_data = patient['patient_data']['medical_data']
            if 'Oncology History' in med_data:
                diagnosis = med_data['Oncology History'].get('Current Diagnosis', 'N/A')
    except:
        diagnosis = 'N/A'
    
    if case_id:
        # Convert to int for matching with caseid_classes
        try:
            case_id = int(case_id)
            case_diagnosis_map[case_id] = diagnosis
        except:
            pass

# Track unique case_ids per class and their diagnoses
class_data = defaultdict(lambda: {'case_ids': set(), 'diagnoses': defaultdict(int), 'patient_diagnoses': {}})

for entry in caseid_classes:
    case_id = entry['case_id']
    classes = entry['class']

    # Handle entries with multiple classes
    for cls in classes:
        if cls:  # Skip empty class entries
            class_data[cls]['case_ids'].add(case_id)
            # Get diagnosis for this case_id
            diagnosis = case_diagnosis_map.get(case_id, 'Unknown')
            class_data[cls]['diagnoses'][diagnosis] += 1
            class_data[cls]['patient_diagnoses'][case_id] = diagnosis

# Sort classes by name
sorted_classes = sorted(class_data.keys())

# Print results in table format
print(f"{'Class':<10} {'Count':<8} {'Most Common Diagnosis'}")
print("-" * 100)

for cls in sorted_classes:
    count = len(class_data[cls]['case_ids'])
    diagnoses = class_data[cls]['diagnoses']

    # Get the most common diagnosis
    if diagnoses:
        most_common = max(diagnoses.items(), key=lambda x: x[1])
        most_common_diagnosis = most_common[0][:60]  # Truncate long diagnoses
    else:
        most_common_diagnosis = 'N/A'

    print(f"{cls:<10} {count:<8} {most_common_diagnosis}")

# Generate Markdown file
markdown_content = "# Classification Brackets Report\n\n"
markdown_content += "## Summary\n\n"
markdown_content += "| Class | Patient Count | Most Common Diagnosis |\n"
markdown_content += "|-------|--------------|----------------------|\n"

for cls in sorted_classes:
    count = len(class_data[cls]['case_ids'])
    diagnoses = class_data[cls]['diagnoses']
    
    if diagnoses:
        most_common = max(diagnoses.items(), key=lambda x: x[1])
        most_common_diagnosis = most_common[0]
    else:
        most_common_diagnosis = 'N/A'
    
    markdown_content += f"| {cls} | {count} | {most_common_diagnosis} |\n"

markdown_content += "\n---\n\n"
markdown_content += "## Detailed Breakdown by Class\n\n"

for cls in sorted_classes:
    count = len(class_data[cls]['case_ids'])
    diagnoses = class_data[cls]['diagnoses']
    patient_diagnoses = class_data[cls]['patient_diagnoses']
    
    markdown_content += f"### {cls}\n\n"
    markdown_content += f"**Total Patients:** {count}\n\n"
    
    # Diagnosis breakdown
    markdown_content += "**Diagnosis Breakdown:**\n\n"
    sorted_diagnoses = sorted(diagnoses.items(), key=lambda x: x[1], reverse=True)
    for diagnosis, diag_count in sorted_diagnoses:
        markdown_content += f"- {diagnosis}: {diag_count} patient(s)\n"
    
    markdown_content += "\n**Patient IDs:**\n\n"
    
    # Group patient IDs by diagnosis
    diagnosis_to_patients = defaultdict(list)
    for patient_id in sorted(class_data[cls]['case_ids']):
        diagnosis = patient_diagnoses.get(patient_id, 'Unknown')
        diagnosis_to_patients[diagnosis].append(patient_id)
    
    # List patients by diagnosis
    for diagnosis in sorted(diagnosis_to_patients.keys()):
        patients = diagnosis_to_patients[diagnosis]
        markdown_content += f"**{diagnosis}:**\n"
        markdown_content += "- " + ", ".join(map(str, sorted(patients))) + "\n\n"
    
    markdown_content += "---\n\n"

# Write to markdown file
with open('class_brackets.md', 'w') as f:
    f.write(markdown_content)

print("\n" + "="*100)
print("Markdown report generated: class_brackets.md")
print("="*100)
