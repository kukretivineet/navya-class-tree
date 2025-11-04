#!/usr/bin/env python3
"""
LLM-based Tree Generator for NAV Classifications

Uses Claude API to automatically generate optimal classification tree structures
based on patient data and pattern analysis.
"""

import json
import os
import re
from typing import Dict, List, Any, Optional
from pathlib import Path

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False
    print("Warning: anthropic package not installed. Install with: pip install anthropic")

from pipeline_utils import (
    PipelineConfig,
    load_json_file,
    save_json_file,
    get_timestamp,
    CLINICAL_WORKFLOW_ORDER,
    print_section_header
)


class TreeGeneratorLLM:
    """Generate classification trees using Claude API"""

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.nav_class = config.nav_class
        self.nav_num = config.nav_num

        # Initialize Claude client
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")

        if not HAS_ANTHROPIC:
            raise ImportError("anthropic package required. Install: pip install anthropic")

        self.client = anthropic.Anthropic(api_key=api_key)

    def load_inputs(self) -> tuple[Dict, Dict]:
        """Load patient data and pattern analysis"""
        patient_data = load_json_file(self.config.patient_data_file)
        pattern_analysis = load_json_file(self.config.pattern_analysis_file)
        return patient_data, pattern_analysis

    def create_prompt(self, patient_data: Dict, pattern_analysis: Dict) -> str:
        """Create LLM prompt for tree generation"""

        total_patients = len(patient_data)
        entry_criteria = pattern_analysis.get('entry_criteria', {})
        branching_fields = pattern_analysis.get('branching_fields', {})
        categories = pattern_analysis.get('categories', {})

        # Format entry criteria
        entry_criteria_text = ""
        for field, info in sorted(entry_criteria.items()):
            if info['type'] == 'ENTRY_CRITERION':
                entry_criteria_text += f"  - {field}: {info['value']} (100% of patients)\n"

        # Format top branching points (sorted by coverage)
        branching_text = ""
        sorted_branches = sorted(
            branching_fields.items(),
            key=lambda x: x[1]['coverage'],
            reverse=True
        )
        for field, info in sorted_branches[:15]:  # Top 15
            coverage = info['coverage']
            unique_values = info['unique_values']
            values = info.get('values', {})

            branching_text += f"\n  - {field} (Coverage: {coverage:.1f}%, {unique_values} unique values)\n"

            # Show value distribution
            sorted_values = sorted(values.items(), key=lambda x: x[1], reverse=True)
            for val, count in sorted_values[:5]:  # Top 5 values
                val_short = str(val)[:50]
                branching_text += f"      → {val_short}: {count} patients\n"

        # Format categories
        categories_text = ""
        for category, fields in sorted(categories.items()):
            categories_text += f"  - {category}: {len(fields)} fields\n"

        # JSON template
        json_template = {
            "metadata": {
                "class": self.nav_class,
                "version": "1.0",
                "generated_at": "ISO_TIMESTAMP",
                "total_patients": total_patients,
                "generation_method": "llm_claude"
            },
            "entry_criteria": {
                "field_name": "value"
            },
            "clinical_workflow_order": CLINICAL_WORKFLOW_ORDER,
            "tree": {
                "root_node": "START",
                "nodes": [
                    {
                        "id": "NODE_ID",
                        "field_name": "field",
                        "category": "category",
                        "type": "decision | terminal",
                        "pathway_prefix": "optional",
                        "description": "node description",
                        "branches": [
                            {"value": "value1", "next": "NEXT_NODE_ID"},
                            {"value": "value2", "next": "NEXT_NODE_ID", "is_terminal": False}
                        ]
                    }
                ]
            },
            "pathway_summary": {
                "total_pathways": 0,
                "primary_branches": 0,
                "decision_levels": 0,
                "terminal_nodes": 0
            }
        }

        prompt = f"""You are an expert medical classification system designer specializing in patient routing for cancer treatment.

Generate an OPTIMAL classification tree structure for {self.nav_class} based on the following data.

## PATIENT DATA SUMMARY
- Total Patients: {total_patients}
- Total Unique Fields: {pattern_analysis.get('total_fields', 'N/A')}

## ENTRY CRITERIA (100% Common Fields - Same Value)
Fields present in ALL patients with identical values:

{entry_criteria_text if entry_criteria_text else "None identified"}

## PRIMARY BRANCHING DECISION POINTS
Fields with multiple values that create routing branches:

{branching_text}

## FIELD CATEGORIES
{categories_text}

## CLINICAL WORKFLOW ORDER (MUST FOLLOW)
{', '.join(CLINICAL_WORKFLOW_ORDER)}

## REQUIREMENTS

1. **Entry Criteria**: Document all fields where 100% of patients have the SAME value
2. **Clinical Workflow**: Follow the order: {' → '.join(CLINICAL_WORKFLOW_ORDER)}
3. **Individual Fields**: Create separate nodes for each field - NEVER combine fields
4. **Complete Expansion**: Expand ALL pathways to terminal nodes - no truncation
5. **Consistent Naming**:
   - Node IDs: Uppercase descriptive (e.g., "LATERALITY", "GRADE_L", "STAGE_L_G2")
   - Pathway prefixes: Build up (L → L_G2 → L_G2_IA → L_G2_IA_T)
   - Terminal nodes: "TERMINAL_" + full pathway
6. **Logical Branching**:
   - Use high-coverage fields first (>60%)
   - Primary branches: laterality, grade, stage
   - Secondary branches: biomarkers, genetics
   - Tertiary: treatment, specific conditions
7. **Terminal Nodes**: Mark final pathway endpoints with is_terminal: true

## OUTPUT FORMAT

Return ONLY valid JSON following this exact structure:

```json
{json.dumps(json_template, indent=2)}
```

## IMPORTANT NOTES

- Focus on fields with >40% coverage for primary branching
- Create realistic pathway expansion based on actual patient data
- Each decision node should have 2-20 branches (not too many)
- Terminal nodes should represent actual patient pathways
- Use clear, medical terminology in descriptions
- Ensure the tree is navigable and unambiguous

Generate the complete classification tree structure as JSON now."""

        return prompt

    def call_llm(self, prompt: str) -> str:
        """Call Claude API to generate tree"""

        print_section_header("Calling Claude API for Tree Generation")
        print(f"Model: claude-sonnet-4-20250514")
        print(f"Max tokens: 16000")

        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=16000,
                temperature=0.1,  # Low temperature for consistent structure
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = response.content[0].text
            print(f"\n✅ API call successful")
            print(f"Response length: {len(content)} characters")

            return content

        except Exception as e:
            print(f"\n❌ API call failed: {e}")
            raise

    def extract_json_from_response(self, response_text: str) -> Dict:
        """Extract JSON from LLM response"""

        # Try to find JSON in code blocks first
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try to find raw JSON
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
            else:
                # Assume entire response is JSON
                json_str = response_text

        try:
            tree_data = json.loads(json_str)
            return tree_data
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse JSON: {e}")
            print(f"Response text (first 500 chars):\n{response_text[:500]}")
            raise

    def validate_tree_structure(self, tree: Dict) -> bool:
        """Validate the generated tree structure"""

        required_keys = ['metadata', 'entry_criteria', 'tree', 'pathway_summary']

        for key in required_keys:
            if key not in tree:
                print(f"❌ Missing required key: {key}")
                return False

        # Validate metadata
        meta_keys = ['class', 'version', 'total_patients']
        for key in meta_keys:
            if key not in tree['metadata']:
                print(f"❌ Missing metadata key: {key}")
                return False

        # Validate tree structure
        if 'nodes' not in tree['tree']:
            print(f"❌ Missing nodes in tree")
            return False

        # Check nodes
        nodes = tree['tree']['nodes']
        if not nodes:
            print(f"❌ No nodes in tree")
            return False

        print(f"✅ Tree structure validated")
        print(f"   - Nodes: {len(nodes)}")
        print(f"   - Entry criteria: {len(tree.get('entry_criteria', {}))}")

        return True

    def enhance_tree_metadata(self, tree: Dict) -> Dict:
        """Add/update metadata"""

        tree['metadata']['generated_at'] = get_timestamp()
        tree['metadata']['class'] = self.nav_class
        tree['metadata']['generation_method'] = 'llm_claude_sonnet4'

        return tree

    def generate_tree(self) -> Dict:
        """Main tree generation pipeline"""

        print_section_header(f"Generating Tree Structure for {self.nav_class}")

        # Load inputs
        print("\n📊 Loading patient data and pattern analysis...")
        patient_data, pattern_analysis = self.load_inputs()
        print(f"   - Patients: {len(patient_data)}")
        print(f"   - Total fields: {pattern_analysis.get('total_fields', 'N/A')}")

        # Create prompt
        print("\n📝 Creating LLM prompt...")
        prompt = self.create_prompt(patient_data, pattern_analysis)
        print(f"   - Prompt length: {len(prompt)} characters")

        # Call LLM
        response = self.call_llm(prompt)

        # Extract JSON
        print("\n🔍 Extracting JSON from response...")
        tree = self.extract_json_from_response(response)

        # Validate
        print("\n✓ Validating tree structure...")
        if not self.validate_tree_structure(tree):
            raise ValueError("Tree validation failed")

        # Enhance metadata
        tree = self.enhance_tree_metadata(tree)

        # Save
        print(f"\n💾 Saving tree structure to: {self.config.tree_structure_file}")
        save_json_file(tree, self.config.tree_structure_file)

        print(f"\n🎉 Tree generation complete!")
        print(f"   - Output: {self.config.tree_structure_file}")
        print(f"   - Nodes: {len(tree['tree']['nodes'])}")
        if 'pathway_summary' in tree:
            summary = tree['pathway_summary']
            print(f"   - Pathways: {summary.get('total_pathways', 'N/A')}")

        return tree


def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Generate classification tree using LLM')
    parser.add_argument('nav_class', help='NAV class (e.g., NAV_1, NAV_23)')
    args = parser.parse_args()

    # Create config
    config = PipelineConfig(args.nav_class)

    # Check inputs exist
    if not config.patient_data_file.exists():
        print(f"❌ Patient data not found: {config.patient_data_file}")
        print("   Run extraction first: python 01_extract_patients.py")
        return 1

    if not config.pattern_analysis_file.exists():
        print(f"❌ Pattern analysis not found: {config.pattern_analysis_file}")
        print("   Run analysis first: python 02_analyze_pattern.py")
        return 1

    # Generate tree
    generator = TreeGeneratorLLM(config)

    try:
        tree = generator.generate_tree()
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
