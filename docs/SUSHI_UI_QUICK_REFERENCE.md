# Sushi UI - Quick Reference Guide

## Access the UI

**URL:** `http://10.0.0.166:5000`

Open this address in any web browser on your network.

---

## Quick Start

1. **Load Backing Track**
   - Select file from dropdown
   - Click "Load File"
   - Set volume (70-80% recommended)
   - Click "Play"

2. **Enable Effects**
   - Scroll to Input 1 or Input 2
   - Toggle effects ON (green)
   - Adjust sliders to taste

3. **Connect MIDI**
   - Click "Reconnect MIDI"
   - Test keyboard

4. **Adjust Master Volume**
   - Use Master Volume slider
   - 100% = Unity gain

---

## Effect Chain Order

### Input 1 (Guitar/Mic)
1. Noise Gate → 2. Compressor → 3. EQ → 4. Amp Sim → 5. Overdrive → 6. Chorus → 7. Flanger → 8. Phaser → 9. Delay → 10. Reverb → 11. Gain

### Input 2 (Tablet)
1. Noise Gate → 2. Overdrive → 3. Chorus → 4. Delay → 5. Reverb → 6. Tremolo → 7. Gain

---

## Common Presets

### Clean Guitar
- Enable: Noise Gate, EQ, Chorus, Reverb, Gain
- EQ: Boost mids slightly
- Chorus: Low rate (0.5), medium amount (0.4)
- Reverb: Small room, low mix (0.2)

### Driven Guitar
- Enable: Noise Gate, Compressor, Amp Sim, Overdrive, Delay, Gain
- Compressor: Medium ratio, fast attack
- Amp Sim: Drive at 50%
- Overdrive: Drive at 60%
- Delay: 400ms, low feedback

### Vocals
- Enable: Noise Gate, Compressor, EQ, Reverb, Delay, Gain
- Compressor: 3:1 ratio, medium attack
- EQ: Cut lows, boost highs
- Reverb: Large room, medium mix
- Delay: Subtle (200ms, low feedback)

---

## Keyboard Shortcuts

*Coming in future version*

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| UI won't load | `sudo systemctl restart sushi-ui.service` |
| No sound | Check master volume, restart Sushi |
| MIDI not working | Click "Reconnect MIDI" button |
| Effects not responding | Restart Sushi, reconnect MIDI |
| Crackling audio | Disable some effects, reduce CPU load |

---

## SSH Commands

```bash
# Access Pi
ssh mind@10.0.0.166
# Password: elk

# Restart UI
sudo systemctl restart sushi-ui.service

# Restart Sushi
sudo systemctl restart sushi
sleep 3
aconnect 16:0 128:0

# View UI logs
sudo journalctl -u sushi-ui.service -f

# View Sushi logs
sudo journalctl -u sushi.service -f
```

---

## API Endpoints (for developers)

**Base URL:** `http://10.0.0.166:5000/api`

- `GET /system/info` - System info
- `GET /playback/status` - Playback status
- `POST /playback/play` - Start playback
- `POST /playback/stop` - Stop playback
- `GET /effects/input1` - Get Input 1 effects
- `POST /effects/input1/{processor}/bypass` - Toggle effect
- `POST /midi/reconnect` - Reconnect MIDI
- `GET /master/volume` - Get master volume
- `POST /master/volume` - Set master volume

---

## File Locations

- **UI Files:** `/home/mind/sushi-ui/`
- **Config File:** `/home/mind/config_files/lune_pod_sushi_config.json`
- **Audio Files:** `/home/mind/soundfiles/`
- **Service File:** `/etc/systemd/system/sushi-ui.service`

---

## Available Backing Tracks

- `slow_rock_90bpm.wav` - 90 BPM rock
- `rock_120bpm.wav` - 120 BPM rock
- `funk_100bpm.wav` - 100 BPM funk with bass
- `uptempo_140bpm.wav` - 140 BPM fast
- `drum_loop.wav` - 120 BPM simple drums

---

## Status Indicators

- **Playing** (Green) - Playback is active
- **Stopped** (Gray) - Playback is stopped
- **Recording** (Red, pulsing) - Recording in progress
- **Effect Active** (Blue border) - Effect is enabled

---

## Tips & Tricks

1. **Start with Noise Gates Active** - Reduces background noise
2. **Use Gain Last** - Final output control per track
3. **Less is More** - Don't enable all effects at once
4. **CPU Warning** - If audio crackles, disable some effects
5. **Order Matters** - Effects are processed in order shown
6. **Experiment** - Try different combinations!

---

## Support

Check documentation: `/tmp/SUSHI_UI_DOCUMENTATION.md`
Or contact system administrator

---

**Version 1.0 - December 28, 2025**
