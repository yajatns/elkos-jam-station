# ElkOS Jam Station

A complete multi-track audio processing system with web-based control interface for Raspberry Pi 4 running ElkOS.

## Overview

This project provides a production-ready jam station setup with:
- **4 tracks**: Guitar/Mic Input, Tablet Input, MIDI Keyboard, Backing Track
- **18 audio effects**: Noise gates, compressors, EQ, amp simulation, modulation, delays, reverbs
- **Web UI**: Browser-based control interface for all parameters
- **Real-time processing**: Low-latency audio with Sushi audio engine

## Features

### Audio Processing
- **Input 1 (Guitar/Mic)**: 11-effect chain including amp sim, overdrive, modulation effects
- **Input 2 (Tablet)**: 7-effect chain with overdrive, chorus, delay, reverb, tremolo
- **MIDI Keyboard**: Piano, electric piano, and synthesizer instruments
- **Backing Track**: Looping WAV file playback with volume control
- **Master Output**: Final gain control

### Web Interface
- **Individual volume controls** for all audio sources (Input1, Input2, MIDI, Backing Track, Master)
- Real-time effect parameter control with visual feedback
- Toggle effects on/off with active state indicators
- Backing track selection and playback control
- MIDI keyboard reconnection and instrument switching
- Recording controls (start/stop/download)
- One-click recording download with timestamped filenames
- Modern responsive UI with Tailwind CSS
- Mobile-friendly touch controls
- Card-based layout (3 columns desktop, 2 tablet, 1 mobile)

## System Requirements

- **Hardware**: Raspberry Pi 4 with HiFiBerry ADC + DAC
- **OS**: ElkOS v1.1.0
- **Audio Engine**: Sushi (comes with ElkOS)
- **Plugins**: Brickworks (internal), MDA VST2
- **Network**: Local network access for web UI

## Quick Start

### 1. Install Config
```bash
# SSH to Pi
ssh mind@10.0.0.166
# Password: elk

# Copy production config
sudo cp config/production_config_v2.json /home/mind/config_files/lune_pod_sushi_config.json

# Restart Sushi
sudo systemctl restart sushi
sleep 3
aconnect 16:0 128:0
```

### 2. Install UI
```bash
# Copy UI files to Pi
scp -r ui/* mind@10.0.0.166:/home/mind/sushi-ui/

# Run setup script
ssh mind@10.0.0.166
cd /home/mind/sushi-ui
chmod +x ../elkos-jam-station/scripts/setup_ui.sh
../elkos-jam-station/scripts/setup_ui.sh
```

### 3. Access UI
Open browser to: `http://10.0.0.166:5000`

## Repository Structure

```
elkos-jam-station/
├── config/
│   ├── production_config_v2.json    # Main Sushi config (current)
│   ├── production_config.json       # Legacy config
│   └── sushi_rpc.proto              # gRPC protocol definitions
│
├── docs/
│   ├── SUSHI_UI_DOCUMENTATION.md    # Complete UI documentation
│   ├── SUSHI_UI_QUICK_REFERENCE.md  # Quick reference guide
│   ├── PRODUCTION_SETUP.md          # Production config documentation
│   └── BRICKWORKS_PLUGINS.md        # Plugin reference
│
├── ui/
│   ├── sushi_ui_backend.py          # Flask backend server
│   ├── requirements.txt             # Python dependencies
│   ├── sushi-ui.service             # Systemd service file
│   └── static/
│       ├── index.html               # Web UI frontend
│       └── app.js                   # Frontend JavaScript
│
├── scripts/
│   ├── setup_ui.sh                  # UI installation script
│   └── verify_production_config.py  # Config verification script
│
└── README.md                         # This file
```

## Configuration Details

### Tracks

1. **input_1_guitar_mic** (Stereo)
   - Input: Hardware channel 0
   - 11 plugins: Noise gate, compressor, EQ, amp sim, overdrive, chorus, flanger, phaser, delay, reverb, gain

2. **input_2_tablet** (Stereo)
   - Input: Hardware channel 1
   - 7 plugins: Noise gate, overdrive, chorus, delay, reverb, tremolo, gain

3. **midi_keyboard** (Stereo)
   - MIDI input from port 0
   - 1 instrument: mdaPiano (switchable to other instruments)

4. **backing_track** (Stereo)
   - WAV file playback with looping
   - Controlled via wav_streamer plugin

5. **master** (Post-track)
   - Final gain control

### Default States

All effects are **bypassed** by default except:
- Noise gates (active)
- Gain controls (active)

This ensures clean audio path on startup with effects ready to enable.

## Available Effects

### Brickworks Internal Plugins
- Noise Gate, Compressor, 3-Band EQ
- Drive/Overdrive, Chorus, Flanger, Phaser, Tremolo
- Gain control

### MDA VST2 Plugins
- mdaCombo (Amp Simulator)
- mdaDelay (Echo/Delay)
- mdaAmbience (Reverb)
- mdaPiano, mdaEPiano, mdaJX10, mdaDX10 (Instruments)

## Web UI Features

### Playback Control
- Select backing track from dropdown
- Load, play, stop controls
- Volume slider (0-100%)
- Status indicator

### Effects Control
- Toggle effects on/off with switches
- Real-time parameter sliders
- Visual feedback (active effects glow blue)
- Parameter value display with units

### MIDI Control
- Reconnect MIDI keyboard button
- Instrument selector (4 instruments available)

### Recording
- Start/Stop recording buttons
- Status indicator (red pulsing when recording)

### Master Volume
- Output level control (0-200%)
- Real-time adjustment

## API Reference

The UI provides a REST API over HTTP:

**Base URL:** `http://10.0.0.166:5000/api`

### Endpoints

- `GET /system/info` - System information
- `GET /playback/files` - List available WAV files
- `GET /playback/status` - Current playback status
- `POST /playback/load` - Load WAV file
- `POST /playback/play` - Start playback
- `POST /playback/stop` - Stop playback
- `POST /playback/volume` - Set playback volume
- `GET /effects/{track}` - Get effects for track
- `POST /effects/{track}/{processor}/bypass` - Toggle effect
- `POST /effects/{track}/{processor}/parameter` - Set parameter
- `POST /midi/reconnect` - Reconnect MIDI keyboard
- `GET /recording/status` - Recording status
- `POST /recording/start` - Start recording
- `POST /recording/stop` - Stop recording
- `GET /recording/info` - Get last recording info (size, date)
- `GET /recording/download` - Download last recording
- `GET /master/volume` - Get master volume
- `POST /master/volume` - Set master volume

See `docs/SUSHI_UI_DOCUMENTATION.md` for complete API documentation.

## Service Management

### Sushi Audio Engine
```bash
sudo systemctl status sushi
sudo systemctl restart sushi
sudo systemctl stop sushi
sudo systemctl start sushi
```

### Web UI
```bash
sudo systemctl status sushi-ui
sudo systemctl restart sushi-ui
sudo systemctl stop sushi-ui
sudo systemctl start sushi-ui
```

### Logs
```bash
# Sushi logs
sudo journalctl -u sushi.service -f

# UI logs
sudo journalctl -u sushi-ui.service -f
```

## Troubleshooting

### UI Not Loading
```bash
sudo systemctl restart sushi-ui.service
```

### Effects Not Responding
```bash
sudo systemctl restart sushi
sleep 3
aconnect 16:0 128:0
```

### MIDI Keyboard Not Working
```bash
# Click "Reconnect MIDI" in UI, or:
aconnect 16:0 128:0
```

### Audio Glitches / High CPU
- Disable some effects to reduce CPU load
- Use Brickworks plugins instead of VST2 (more efficient)
- Check CPU usage: `htop`

## Development

### Running UI Locally
```bash
cd ui
python3 sushi_ui_backend.py
```

### Making Changes
1. Edit files locally
2. Test changes
3. Upload to Pi:
```bash
scp file.py mind@10.0.0.166:/home/mind/sushi-ui/
```
4. Restart service:
```bash
ssh mind@10.0.0.166 "sudo systemctl restart sushi-ui"
```

### Verifying Config
```bash
ssh mind@10.0.0.166
python3 /path/to/verify_production_config.py
```

## Technologies Used

- **ElkOS** - Real-time Linux audio OS
- **Sushi** - Headless DAW and plugin host
- **Brickworks** - DSP library for audio effects
- **MDA VST2** - Classic audio plugin collection
- **Flask** - Python web framework
- **elkpy** - Python gRPC client for Sushi
- **HTML/CSS/JavaScript** - Web frontend

## Performance

**Typical CPU Usage:**
- Input 1 (11 plugins): ~40-50%
- Input 2 (7 plugins): ~20-25%
- MIDI + Backing: ~10-15%
- **Total:** ~70-90% CPU usage

**Audio Quality:**
- Sample rate: 48 kHz
- Latency: < 10ms (depends on buffer size)
- Channels: 2 in, 2 out (stereo)

## Future Enhancements

- [ ] Preset save/load system
- [ ] Real-time audio meters and visualization
- [ ] MIDI learn for CC parameter control
- [ ] Instrument switching without config reload
- [ ] Recording with automatic file naming
- [ ] Session history / undo functionality
- [ ] Mobile app (React Native / Flutter)

## Credits

**Created:** December 28, 2025
**Platform:** ElkOS v1.1.0 on Raspberry Pi 4
**Audio Engine:** Sushi by Elk Audio
**Plugins:** Brickworks (Elk Audio), MDA VST2

## License

*Add license information here*

## Support

For detailed documentation, see:
- `docs/SUSHI_UI_DOCUMENTATION.md` - Complete UI documentation
- `docs/SUSHI_UI_QUICK_REFERENCE.md` - Quick reference
- `docs/PRODUCTION_SETUP.md` - Production config details
- `docs/BRICKWORKS_PLUGINS.md` - Plugin reference

---

**Happy Jamming! 🎸🎹🎤**
