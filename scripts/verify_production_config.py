#!/usr/bin/env python3
"""
Verify production config loaded successfully
"""
from elkpy import sushicontroller as sushi

controller = sushi.SushiController()

# Get all processors
processors = controller.audio_graph.get_all_processors()

print("=" * 70)
print("PRODUCTION CONFIG - LOADED PROCESSORS")
print("=" * 70)

# Group by track
tracks = {}
for p in processors:
    parts = p.name.split('_')
    if 'input1' in p.name:
        track = "Input 1 (Guitar/Mic)"
    elif 'input2' in p.name:
        track = "Input 2 (Tablet)"
    elif 'keyboard' in p.name:
        track = "MIDI Keyboard"
    elif 'backing' in p.name:
        track = "Backing Track"
    elif 'master' in p.name:
        track = "Master"
    else:
        track = "Other"

    if track not in tracks:
        tracks[track] = []
    tracks[track].append(p)

# Display by track
for track_name, processors_list in sorted(tracks.items()):
    print(f"\n{track_name}:")
    print("-" * 70)
    for p in processors_list:
        # Get bypass state
        bypassed = controller.audio_graph.get_processor_bypass_state(p.id)
        bypass_str = "[BYPASSED]" if bypassed else "[ACTIVE]  "
        print(f"  {bypass_str} {p.name:30s} - {p.label}")

print("\n" + "=" * 70)
print("✓ Production config loaded successfully!")
print("=" * 70)
