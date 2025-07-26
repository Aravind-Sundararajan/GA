#!/usr/bin/env python3
"""
Test script to debug the data loader and see what's being parsed from the XML.
"""

from ga_sc.data import SC2DataLoader
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def test_data_loader():
    """Test the data loader to see what's being parsed."""
    print("🔍 Testing Data Loader")
    print("=" * 50)

    # Create data loader
    loader = SC2DataLoader()

    # Test getting units for Protoss
    print("📦 Testing Protoss Units:")
    units_data = loader.get_units("Protoss")
    print(f"   Units found: {len(units_data.get('Protoss', []))}")
    for unit in units_data.get('Protoss', [])[:5]:  # Show first 5
        print(f"   - {unit}")

    # Test getting buildings for Protoss
    print("\n🏗️ Testing Protoss Buildings:")
    buildings_data = loader.get_buildings("Protoss")
    print(f"   Buildings found: {len(buildings_data.get('Protoss', []))}")
    for building in buildings_data.get('Protoss', [])[:5]:  # Show first 5
        print(f"   - {building}")

    # Test getting research for Protoss
    print("\n🔬 Testing Protoss Research:")
    research_data = loader.get_research("Protoss")
    print(f"   Research found: {len(research_data.get('Protoss', []))}")
    for research in research_data.get('Protoss', [])[:5]:  # Show first 5
        print(f"   - {research}")

    # Test specific lookups
    print("\n🎯 Testing Specific Lookups:")

    # Look for Probe
    probe_found = False
    for unit in units_data.get('Protoss', []):
        if unit['name'] == 'Probe':
            print(f"   ✅ Probe found: {unit}")
            probe_found = True
            break
    if not probe_found:
        print("   ❌ Probe not found")

    # Look for Pylon
    pylon_found = False
    for building in buildings_data.get('Protoss', []):
        if building['name'] == 'Pylon':
            print(f"   ✅ Pylon found: {building}")
            pylon_found = True
            break
    if not pylon_found:
        print("   ❌ Pylon not found")


if __name__ == "__main__":
    test_data_loader()
