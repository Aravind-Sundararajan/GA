#!/usr/bin/env python3
"""
Debug script to test SC2Command execution and race data structure.
"""

from ga_sc.data import SC2DataLoader
from ga_sc.SC2.enums import SC2Race
from ga_sc.SC2.state import SC2State
from ga_sc.SC2.command import SC2Command, CommandType
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def create_mock_building(name, game_start_count=0, is_base=False, provided_supply=0):
    """Create a mock building with all required methods."""
    return type('Building', (), {
        'get_name': lambda self: name,
        'get_game_start_count': lambda self: game_start_count,
        'get_game_start_larvae_count': lambda self: 0,
        'get_game_start_production_boost': lambda self: 0,
        'get_larvae_spawn_time': lambda self: 0.0,
        'get_initial_status': lambda self: 0,
        'get_game_start_status': lambda self: 0,
        'get_initial_status_list': lambda self: [],
        'get_initial_status_durations': lambda self: [],
        'get_game_start_status_list': lambda self: [],
        'get_game_start_status_durations': lambda self: [],
        'get_energy_recharge_rate': lambda self: 0.0,
        'is_base': lambda self: is_base,
        'is_geyser_building': lambda self: False,
        'get_provided_supply': lambda self: provided_supply,
        'get': lambda self, key, default=None: {
            'game_start_count': game_start_count,
            'provided_supply': provided_supply
        }.get(key, default)
    })()


def create_mock_unit(name, game_start_count=0, is_worker=False):
    """Create a mock unit with all required methods."""
    return type('Unit', (), {
        'get_name': lambda self: name,
        'get_game_start_count': lambda self: game_start_count,
        'is_worker': lambda self: is_worker,
        'get_energy_recharge_rate': lambda self: 0.0,
        'get_mineral_income_rate': lambda self: 0.0,
        'get': lambda self, key, default=None: {
            'game_start_count': game_start_count,
            'is_worker': is_worker
        }.get(key, default)
    })()


def debug_command_execution():
    """Debug command execution and race data structure."""
    print("🔍 Debugging Command Execution")
    print("=" * 50)

    # Load race data
    data_loader = SC2DataLoader()
    # Create a simple race data structure for testing
    race_data = type('RaceData', (), {
        'buildings': [
            create_mock_building('Nexus', game_start_count=1,
                                 is_base=True, provided_supply=15),
            create_mock_building('Pylon', game_start_count=0,
                                 is_base=False, provided_supply=8),
            create_mock_building('Gateway', game_start_count=0,
                                 is_base=False, provided_supply=0),
            create_mock_building(
                'CyberneticsCore', game_start_count=0, is_base=False, provided_supply=0),
            create_mock_building(
                'DarkShrine', game_start_count=0, is_base=False, provided_supply=0),
        ],
        'units': [
            create_mock_unit('Probe', game_start_count=4, is_worker=True),
            create_mock_unit('Zealot', game_start_count=0, is_worker=False),
            create_mock_unit('Stalker', game_start_count=0, is_worker=False),
            create_mock_unit(
                'DarkTemplar', game_start_count=0, is_worker=False),
        ],
        'research': [
            'DarkTemplarBlink',
            'Blink',
            'Charge',
        ]
    })()

    print(f"✅ Race data loaded: {type(race_data)}")

    # Check race data structure
    if hasattr(race_data, 'buildings'):
        print(f"📦 Buildings: {len(race_data.buildings)} items")
        if len(race_data.buildings) > 0:
            print(f"   First building: {race_data.buildings[0]}")
            if hasattr(race_data.buildings[0], 'get_name'):
                print(
                    f"   First building name: {race_data.buildings[0].get_name()}")
    else:
        print("❌ No buildings attribute found")

    if hasattr(race_data, 'units'):
        print(f"⚔️ Units: {len(race_data.units)} items")
        if len(race_data.units) > 0:
            print(f"   First unit: {race_data.units[0]}")
            if hasattr(race_data.units[0], 'get_name'):
                print(f"   First unit name: {race_data.units[0].get_name()}")
    else:
        print("❌ No units attribute found")

    # Create state
    print("Creating state...")
    state = SC2State(SC2Race.PROTOSS, race_data)
    print(f"✅ State created")
    print(f"   Initial minerals: {state.minerals}")
    print(f"   Initial gas: {state.gas}")
    print(f"   Initial supply: {state.supply}")
    print(f"   Worker count: {state.worker_count}")
    print(f"   Supply cap: {state.supply_cap}")

    # Manually call set_initial_state to see if that helps
    print("Calling set_initial_state...")
    try:
        print("   About to call _reset_state...")
        state._reset_state()
        print(f"   After _reset_state - minerals: {state.minerals}")

        print("   About to call _add_initial_buildings...")
        state._add_initial_buildings([])
        print(f"   After _add_initial_buildings - minerals: {state.minerals}")

        print("   About to call _add_initial_units...")
        print(
            f"   Debug: state._add_initial_units = {state._add_initial_units}")
        try:
            print("   About to execute _add_initial_units...")
            state._add_initial_units([])
            print("   _add_initial_units completed successfully")
            print(f"   After _add_initial_units - minerals: {state.minerals}")
        except Exception as e:
            print(f"   ❌ Exception in _add_initial_units: {e}")
            import traceback
            traceback.print_exc()

        print("   About to call _start_mining...")
        state._start_mining()
        print(f"   After _start_mining - minerals: {state.minerals}")

        print(f"   After set_initial_state - minerals: {state.minerals}")
        print(f"   After set_initial_state - gas: {state.gas}")
        print(f"   After set_initial_state - supply: {state.supply}")
        print(
            f"   After set_initial_state - worker count: {state.worker_count}")
        print(f"   After set_initial_state - supply cap: {state.supply_cap}")
    except Exception as e:
        print(f"   ❌ Exception in set_initial_state: {e}")
        import traceback
        traceback.print_exc()

    # Test direct call to _add_initial_units
    print("\n🧪 Testing direct call to _add_initial_units...")
    state.minerals = 0.0  # Reset minerals
    print(f"   Before direct call - minerals: {state.minerals}")
    try:
        state._add_initial_units([])
        print(f"   After direct call - minerals: {state.minerals}")
    except Exception as e:
        print(f"   ❌ Exception in direct call: {e}")
        import traceback
        traceback.print_exc()

    # Test if the method is actually being called by checking the test value
    print(f"   Test value check - minerals: {state.minerals}")
    if state.minerals == 999.0:
        print("   ✅ Method is being executed (test value found)")
    else:
        print("   ❌ Method is NOT being executed (test value not found)")

    # Check the method source
    import inspect
    print(f"   Method source: {inspect.getsource(state._add_initial_units)}")

    # Manually add minerals to test if commands work
    print("Adding minerals manually for testing...")
    state.minerals = 200.0
    print(f"   Manual minerals: {state.minerals}")

    # Test building command
    print("\n🏗️ Testing building command...")
    building_cmd = SC2Command(
        command_type=CommandType.BUILD_BUILDING,
        data={"building_name": "Pylon"}
    )

    # Get building costs
    costs = building_cmd._get_building_costs("Pylon", state)
    print(f"   Pylon costs: {costs}")

    # Execute command
    success = building_cmd.execute(state)
    print(f"   Command execution: {'✅ Success' if success else '❌ Failed'}")
    print(f"   Final minerals: {state.minerals}")
    print(f"   Final gas: {state.gas}")
    print(f"   Final supply: {state.supply}")

    # Test unit command
    print("\n⚔️ Testing unit command...")
    unit_command = SC2Command(
        command_type=CommandType.BUILD_UNIT,
        data={"unit_name": "Probe"}
    )

    # Debug: Check what race is being used
    print(
        f"   Debug: Command race attribute: {getattr(unit_command, 'race', 'None')}")
    print(f"   Debug: State race: {state.race}")
    print(
        f"   Debug: State race name: {state.race.name if hasattr(state.race, 'name') else 'No name attribute'}")

    # Test the data loader directly
    loader = SC2DataLoader()
    units_data = loader.get_units("Protoss")
    print(
        f"   Debug: Protoss units found: {len(units_data.get('Protoss', []))}")
    probe_found = False
    for unit in units_data.get('Protoss', []):
        if unit['name'] == 'Probe':
            print(f"   Debug: Found Probe in data loader: {unit}")
            probe_found = True
            break
    if not probe_found:
        print("   Debug: Probe not found in data loader")

    costs = unit_command._get_unit_costs("Probe", state)
    print(f"   Probe costs: {costs}")

    success = unit_command.execute(state)
    print(f"   Command execution: {'✅ Success' if success else '❌ Failed'}")
    print(f"   Final minerals: {state.minerals}")
    print(f"   Final gas: {state.gas}")
    print(f"   Final supply: {state.supply}")


if __name__ == "__main__":
    debug_command_execution()
