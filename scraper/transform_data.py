#!/usr/bin/env python3
"""
Turn the raw scraper output into public/distros.json.
"""

import json
import argparse
import re
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


# Color palette for different distribution families
FAMILY_COLORS = {
    # Major families
    'Debian': '#bf1238',
    'Ubuntu': '#dd4814',
    'Red Hat': '#ee0000',
    'Fedora': '#294172',
    'Arch': '#1793d1',
    'Gentoo': '#54487a',
    'Slackware': '#000000',
    'SUSE': '#73ba25',
    'openSUSE': '#73ba25',
    'Mandriva': '#1c4587',
    'Independent': '#666666',
    
    # Other notable families
    'Android': '#3ddc84',
    'Void': '#478061',
    'Alpine': '#0d597f',
    'NixOS': '#5277c3',
    'Clear Linux': '#0095d5',
}

# Default color for unknown families
DEFAULT_COLOR = '#888888'


def generate_color_for_family(family: str, existing_colors: set) -> str:
    """
    Generate a color for a distribution family
    """
    if family in FAMILY_COLORS:
        return FAMILY_COLORS[family]
    
    # Generate a deterministic color based on the family name
    # Use hash to get a consistent color for the same family
    hash_val = hash(family)
    
    # Generate HSL color with good saturation and lightness
    hue = abs(hash_val) % 360
    saturation = 60 + (abs(hash_val >> 8) % 30)  # 60-90%
    lightness = 45 + (abs(hash_val >> 16) % 20)  # 45-65%
    
    # Convert HSL to hex (simplified)
    # For now, just return a hex color based on hue
    r = int(255 * (lightness / 100))
    g = int(255 * (saturation / 100))
    b = int(255 * ((360 - hue) / 360))
    
    return f'#{r:02x}{g:02x}{b:02x}'


def clean_description(description: str) -> str:
    """
    Clean description text by removing DistroWatch metadata.
    Removes patterns like '<distro name> Last Update: YYYY-MM-DD HH:MM UTC'
    """
    if not description:
        return ''
    
    # Remove "Last Update: ..." pattern
    cleaned = re.sub(r'\s*Last Update:.*?UTC\.?', '', description, flags=re.IGNORECASE)
    
    # Remove leading distro name if it starts the description
    # Pattern: "DistroName is a..." or "DistroName: description"
    cleaned = re.sub(r'^[A-Za-z0-9\s]+(?:is a|:)\s*', '', cleaned).strip()
    
    # Remove any remaining leading/trailing whitespace
    cleaned = cleaned.strip()
    
    return cleaned


def normalize_parent_name(parent: str, distro_names: set) -> Optional[str]:
    """
    Normalize parent distribution name to match actual distribution IDs
    Handles cases like "Debian GNU/Linux" -> "debian"
    """
    if not parent:
        return None
    
    parent = parent.strip()
    parent_lower = parent.lower()
    
    # 1. Direct match
    if parent_lower in distro_names:
        return parent_lower
    
    # 2. Try common variants/sub-strings
    # e.g., "Arch Linux" -> "arch"
    clean_variants = [
        parent_lower.replace(' linux', '').strip(),
        parent_lower.replace(' gnu/linux', '').strip(),
        parent_lower.replace(' os', '').strip(),
        re.sub(r'\(.*?\)', '', parent_lower).strip(), # remove things like "(stable)"
    ]
    
    for variant in clean_variants:
        if variant in distro_names:
            return variant
            
    # 3. Word-by-word fallback (Aggressive)
    # Check if any single word in the parent name is a known distro
    # Useful for "Based on: Debian (Stable), Ubuntu (LTS)"
    words = re.findall(r'[a-z0-9]+', parent_lower)
    for word in words:
        if word in distro_names and word not in ['linux', 'gnu', 'independent', 'fork']:
            return word
            
    return None


def convert_date_format(date_str: str) -> str:
    """
    Convert date from YYYY-MM-DD to YYYY.MM.DD format expected by the app
    """
    if not date_str:
        return ''
    
    try:
        # Parse and reformat
        parts = date_str.split('-')
        if len(parts) == 3:
            year, month, day = parts
            return f"{year}.{month}.{day}"
        elif len(parts) == 2:
            year, month = parts
            return f"{year}.{month}.01"
        elif len(parts) == 1:
            return f"{parts[0]}.01.01"
    except Exception:
        pass
    
    return date_str


def transform_distros(raw_data: List[Dict]) -> List[Dict]:
    """
    Transform raw DistroWatch data to React app format
    """
    # First pass: collect all distribution IDs
    distro_ids = {d['id'].lower() for d in raw_data}
    
    # Second pass: transform each distribution
    transformed = []
    used_colors = set()
    
    for distro in raw_data:
        # Determine parent
        parent = None
        if distro.get('parent'):
            parent = normalize_parent_name(distro['parent'], distro_ids)
        elif distro.get('based_on') and distro['based_on'].lower() != 'independent':
            parent = normalize_parent_name(distro['based_on'], distro_ids)
        
        # SPECIAL FIX: Ubuntu context
        if distro['id'] == 'ubuntu':
            parent = 'debian'
        else:
            # Check if name contains Ubuntu (e.g. Kubuntu, Xubuntu, Ubuntu Studio)
            # OR if based_on/description specifically mentions Ubuntu
            based_on = distro.get('based_on', '')
            desc = distro.get('description', '')
            
            # Targeted Ubuntu flavor check: Kubuntu, Lubuntu, Xubuntu, Ubuntu Studio, etc.
            is_ubuntu_flavor = any(f in distro['name'] for f in ['Kubuntu', 'Lubuntu', 'Xubuntu', 'Ubuntu Studio', 'Ubuntu MATE', 'Ubuntu Kylin', 'Ubuntu Budgie', 'Ubuntu Unity', 'Ubuntu Cinnamon', 'Edubuntu'])
            
            if is_ubuntu_flavor or 'Ubuntu' in based_on or 'Ubuntu-based' in desc or 'based on Ubuntu' in desc:
                if parent != 'ubuntu' and 'ubuntu' in distro_ids:
                    parent = 'ubuntu'

        # Determine root family for coloring
        root_family = parent if parent else 'Independent'
        if parent and parent in FAMILY_COLORS:
            color = FAMILY_COLORS[parent]
        else:
            color = generate_color_for_family(root_family, used_colors)
        used_colors.add(color)
        
        # Build transformed entry with all fields
        entry = {
            'id': distro['id'],
            'name': distro['name'],
            'color': color,
            'parent': parent,
            'start': convert_date_format(distro.get('start', '')),
            'stop': convert_date_format(distro.get('stop', '')),
            'icon': distro.get('logo', ''),  # Use the logo URL from scraper
            'url': distro.get('url', ''),
            
            # New fields for enhanced info panel
            'description': clean_description(distro.get('description', '')),
            'popularity': distro.get('popularity'),
            'origin': distro.get('origin', ''),
            'status': distro.get('status', ''),
            'based_on': distro.get('based_on', ''),
            'architecture': distro.get('architecture', ''),
            'desktop': distro.get('desktop', ''),
            'category': distro.get('category', '')
        }
        
        transformed.append(entry)
    
    
    # Sort by start date (oldest first)
    transformed.sort(key=lambda x: x['start'] if x['start'] else '9999')

    return validate_ancestry(transformed)


def validate_ancestry(distros: List[Dict]) -> List[Dict]:
    """
    Run a single unified ancestry-integrity pass across `distros`:
    1. Recover orphaned, `'fork'`, or self-parent references from `based_on`
       (never assigning a distribution as its own parent), else clear to None.
    2. Break any parent cycles deterministically before output.
    """
    canonical_ids = {d['id'].lower(): d['id'] for d in distros if d.get('id')}
    valid_ids_lower = set(canonical_ids.keys())

    def resolve_valid_parent(candidate_id: Optional[str], self_id_lower: str) -> Optional[str]:
        if not candidate_id:
            return None
        key = candidate_id.lower()
        if key == 'fork' or key == self_id_lower:
            return None
        return canonical_ids.get(key)

    for distro in distros:
        distro_id_lower = distro.get('id', '').lower()
        current_parent = distro.get('parent')

        if not current_parent:
            continue

        resolved = resolve_valid_parent(current_parent, distro_id_lower)
        if resolved:
            distro['parent'] = resolved
            continue

        new_parent = None
        if distro.get('based_on'):
            for candidate in (c.strip() for c in distro['based_on'].split(',')):
                if candidate.lower() == 'fork':
                    continue
                new_parent = resolve_valid_parent(normalize_parent_name(candidate, valid_ids_lower), distro_id_lower)
                if new_parent:
                    break

        distro['parent'] = new_parent

    id_map = {d['id']: d for d in distros if d.get('id')}
    visited = set()
    stack = set()

    def break_cycles(node_id: str) -> None:
        if node_id in stack:
            print(f"  Breaking cycle at {node_id}")
            id_map[node_id]['parent'] = None
            return
        if node_id in visited:
            return

        visited.add(node_id)
        stack.add(node_id)
        node = id_map.get(node_id)
        if node and node.get('parent'):
            break_cycles(node['parent'])
        stack.remove(node_id)

    for distro_id in sorted(id_map.keys()):
        break_cycles(distro_id)

    return distros


# Fields that change over time on DistroWatch and should always be refreshed.
VOLATILE_FIELDS = (
    'status', 'stop', 'popularity', 'desktop', 'architecture',
    'category', 'origin', 'based_on', 'url',
)

# Fields that are hand-edited in the committed dataset; the existing value
# wins whenever it is non-empty.
CURATED_FIELDS = ('description', 'parent', 'start', 'name', 'icon', 'color')


def merge_record(existing: Dict, new: Dict) -> Dict:
    """
    Merge one freshly scraped record into an existing one.

    Curated fields keep the existing value unless it is empty; volatile
    fields take the scraped value unless the scrape came back empty.
    """
    merged = dict(existing)

    for key in VOLATILE_FIELDS:
        new_value = new.get(key)
        if new_value not in (None, ''):
            merged[key] = new_value

    for key in CURATED_FIELDS:
        if merged.get(key) in (None, '') and new.get(key) not in (None, ''):
            merged[key] = new[key]

    # A distribution that has come back to life should lose its stop date.
    if new.get('status', '').lower() == 'active' and not new.get('stop'):
        merged['stop'] = ''

    return merged


def merge_with_existing(new_data: List[Dict], existing_file: Path) -> List[Dict]:
    """
    Merge new scraped data with existing data, preserving manual edits.
    Uses case-insensitive ID matching to prevent duplicate entries like 'Debian' vs 'debian'.
    """
    if not existing_file.exists():
        print(f"No existing file found at {existing_file}, using new data only")
        return new_data
    
    print(f"Merging with existing data from {existing_file}")
    
    try:
        with open(existing_file, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
    except Exception as e:
        print(f"Error loading existing data: {e}. Using new data only.")
        return new_data
    
    return merge_records(new_data, existing_data)


def merge_records(new_data: List[Dict], existing_data: List[Dict]) -> List[Dict]:
    """Pure merge of two record lists; see merge_record for the field policy."""
    new_by_id = {d['id'].lower(): d for d in new_data}
    
    merged = []
    processed_ids = set()
    
    # Pass 1: Keep existing entries, updating with new info where available
    for distro in existing_data:
        original_id = distro.get('id', '')
        distro_id = original_id.lower()
        
        if not distro_id or distro_id in processed_ids:
            continue
            
        if distro_id in new_by_id:
            merged.append(merge_record(distro, new_by_id[distro_id]))
        else:
            # Keep existing distribution as-is
            merged.append(dict(distro))
            
        processed_ids.add(distro_id)
    
    # Pass 2: Add entirely new distributions from the scrape
    for distro_id, distro in new_by_id.items():
        if distro_id not in processed_ids:
            print(f"  New distribution found: {distro['name']}")
            merged.append(dict(distro))
            processed_ids.add(distro_id)
            
    # Final sort: Older start dates first
    merged.sort(key=lambda x: x['start'] if x.get('start') else '9999')
    
    return validate_ancestry(merged)


def main():
    parser = argparse.ArgumentParser(
        description='Transform raw DistroWatch data to React app format'
    )
    parser.add_argument(
        '--input', '-i',
        default='distros_raw.json',
        help='Input raw JSON file (default: distros_raw.json)'
    )
    parser.add_argument(
        '--output', '-o',
        default='../public/distros.json',
        help='Output transformed JSON file (default: ../public/distros.json)'
    )
    parser.add_argument(
        '--merge',
        action='store_true',
        help='Merge with existing distros.json, preserving manual edits'
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        return 1
    
    print("=" * 60)
    print("DistroWatch Data Transformer")
    print("=" * 60)
    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print()
    
    # Load raw data
    print("Loading raw data...")
    with open(input_path, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)
    
    print(f"Loaded {len(raw_data)} distributions")
    
    # Transform
    print("Transforming data...")
    transformed = transform_distros(raw_data)
    
    # Merge if requested (merge_records and transform_distros both run validate_ancestry)
    if args.merge:
        transformed = merge_with_existing(transformed, output_path)

    # Save output
    print(f"Saving to {output_path}...")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(transformed, f, indent=None, ensure_ascii=False)
    
    print()
    print("=" * 60)
    print(f"Success! Transformed {len(transformed)} distributions")
    print("=" * 60)
    
    # Print some statistics
    active_count = sum(1 for d in transformed if not d['stop'])
    discontinued_count = len(transformed) - active_count
    root_count = sum(1 for d in transformed if not d['parent'])
    
    print(f"\nStatistics:")
    print(f"  Total distributions: {len(transformed)}")
    print(f"  Active: {active_count}")
    print(f"  Discontinued: {discontinued_count}")
    print(f"  Root distributions: {root_count}")
    
    return 0


if __name__ == '__main__':
    exit(main())
