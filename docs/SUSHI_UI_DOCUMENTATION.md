# Sushi UI - Web Interface Documentation

**Created:** December 28, 2025
**Version:** 1.0
**Purpose:** Web-based control interface for ElkOS Jam Station

---

## Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Installation](#installation)
4. [API Reference](#api-reference)
5. [UI Features](#ui-features)
6. [Usage Guide](#usage-guide)
7. [Troubleshooting](#troubleshooting)
8. [Future Enhancements](#future-enhancements)

---

## Overview

The Sushi UI is a web-based control interface for the ElkOS jam station. It provides real-time control of audio effects, playback, MIDI routing, recording, and master volume through an intuitive browser interface.

### Key Features

- **Playback Control** - Load and play backing tracks with volume control
- **Effects Management** - Enable/disable and adjust parameters for 18 audio effects across 2 input channels
- **MIDI Control** - Reconnect MIDI keyboards and manage instrument selection
- **Recording** - Start/stop audio recording
- **Master Volume** - Control final output level
- **Real-time Updates** - Status indicators refresh every 2 seconds
- **Responsive Design** - Works on desktop, tablet, and mobile devices

### Technology Stack

**Backend:**
- Python 3.12
- Flask 3.1.0 (Web framework)
- Flask-CORS 6.0.2 (Cross-origin support)
- elkpy 1.0.0 (Sushi gRPC client)

**Frontend:**
- HTML5
- CSS3 (Modern gradient design)
- Vanilla JavaScript (No framework dependencies)

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Browser                         │
│                    (Any device on network)                  │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP/REST API
                      │ Port 5000
┌─────────────────────▼───────────────────────────────────────┐
│                   Flask Web Server                          │
│              (sushi_ui_backend.py)                          │
│   - REST API endpoints                                      │
│   - File serving (static HTML/CSS/JS)                       │
│   - Request routing and validation                          │
└─────────────────────┬───────────────────────────────────────┘
                      │ elkpy / gRPC
                      │ Port 51051
┌─────────────────────▼───────────────────────────────────────┐
│                   Sushi Audio Engine                        │
│   - Audio processing                                        │
│   - Plugin hosting                                          │
│   - MIDI routing                                            │
│   - Real-time DSP                                           │
└─────────────────────────────────────────────────────────────┘
```

### File Structure

```
/home/mind/sushi-ui/
├── sushi_ui_backend.py       # Flask backend server
├── static/
│   ├── index.html             # Main UI page
│   └── app.js                 # Frontend JavaScript
├── sushi-ui.service           # Systemd service file
└── setup_ui.sh                # Installation script
```

---

## Installation

### Prerequisites

- Raspberry Pi 4 with ElkOS v1.1.0
- Sushi audio engine running
- Python 3.12+
- pip3
- Network connectivity

### Step 1: Upload Files to Pi

Files are already uploaded to `/home/mind/sushi-ui/`

### Step 2: Install Dependencies

```bash
ssh mind@10.0.0.166
cd /home/mind/sushi-ui
pip3 install flask flask-cors --break-system-packages
```

### Step 3: Setup Systemd Service

```bash
sudo cp sushi-ui.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable sushi-ui.service
sudo systemctl start sushi-ui.service
```

### Step 4: Verify Installation

```bash
# Check service status
sudo systemctl status sushi-ui.service

# Test API endpoint
curl http://localhost:5000/api/system/info
```

### Access the UI

Open a web browser and navigate to:
```
http://10.0.0.166:5000
```

---

## API Reference

All API endpoints are RESTful and return JSON responses.

### System Information

#### GET /api/system/info
Get system information including samplerate, playing mode, and tempo.

**Response:**
```json
{
  "success": true,
  "samplerate": 48000.0,
  "playing_mode": "2",
  "tempo": 120.0
}
```

---

### Playback Control (WAV Streamer)

#### GET /api/playback/files
List all available WAV files in `/home/mind/soundfiles/`

**Response:**
```json
{
  "success": true,
  "files": ["slow_rock_90bpm.wav", "rock_120bpm.wav", "funk_100bpm.wav"]
}
```

#### GET /api/playback/status
Get current playback status

**Response:**
```json
{
  "success": true,
  "file": "slow_rock_90bpm.wav",
  "playing": false,
  "volume": 1.0
}
```

#### POST /api/playback/load
Load a new WAV file

**Request:**
```json
{
  "file": "rock_120bpm.wav"
}
```

**Response:**
```json
{
  "success": true
}
```

#### POST /api/playback/play
Start playback

**Response:**
```json
{
  "success": true
}
```

#### POST /api/playback/stop
Stop playback

**Response:**
```json
{
  "success": true
}
```

#### POST /api/playback/volume
Set playback volume

**Request:**
```json
{
  "volume": 0.75
}
```

**Response:**
```json
{
  "success": true
}
```

---

### Effects Control

#### GET /api/effects/{track}
Get all effects for a track (input1 or input2)

**Example:** `/api/effects/input1`

**Response:**
```json
{
  "success": true,
  "effects": [
    {
      "id": 1,
      "name": "input1_noise_gate",
      "label": "Noise gate",
      "bypassed": false,
      "parameters": [
        {
          "id": 0,
          "name": "threshold",
          "label": "Threshold",
          "value": 0.31,
          "min": 0.0,
          "max": 1.0,
          "unit": ""
        }
      ]
    }
  ]
}
```

#### POST /api/effects/{track}/{processor}/bypass
Set bypass state for an effect

**Example:** `/api/effects/input1/input1_overdrive/bypass`

**Request:**
```json
{
  "bypassed": false
}
```

**Response:**
```json
{
  "success": true
}
```

#### POST /api/effects/{track}/{processor}/parameter
Set parameter value for an effect

**Example:** `/api/effects/input1/input1_overdrive/parameter`

**Request:**
```json
{
  "parameter": "gain",
  "value": 0.7
}
```

**Response:**
```json
{
  "success": true
}
```

---

### MIDI Control

#### POST /api/midi/reconnect
Reconnect MIDI keyboard using aconnect

**Response:**
```json
{
  "success": true
}
```

#### GET /api/midi/instruments
Get available instrument programs

**Response:**
```json
{
  "success": true,
  "current": "mdaPiano.so",
  "instruments": [
    {"name": "Piano", "plugin": "mdaPiano.so"},
    {"name": "Electric Piano", "plugin": "mdaEPiano.so"}
  ],
  "note": "Switching instruments requires config reload"
}
```

---

### Recording Control

#### GET /api/recording/status
Get recording status

**Response:**
```json
{
  "success": true,
  "recording": false
}
```

#### POST /api/recording/start
Start recording

**Response:**
```json
{
  "success": true
}
```

#### POST /api/recording/stop
Stop recording

**Response:**
```json
{
  "success": true
}
```

---

### Master Volume

#### GET /api/master/volume
Get master volume

**Response:**
```json
{
  "success": true,
  "volume": 1.0
}
```

#### POST /api/master/volume
Set master volume

**Request:**
```json
{
  "volume": 0.85
}
```

**Response:**
```json
{
  "success": true
}
```

---

## UI Features

### 1. Playback Panel

![Playback Control](playback-panel.png)

**Features:**
- **File Selector** - Dropdown menu to select backing track
- **Load File** - Button to load selected file into wav_streamer
- **Volume Slider** - Control playback volume (0-100%)
- **Play/Stop Buttons** - Start and stop playback
- **Status Indicator** - Shows "Playing" (green) or "Stopped" (gray)

**How to Use:**
1. Select a backing track from the dropdown
2. Click "Load File" to load it
3. Adjust volume slider to desired level
4. Click "Play" to start playback
5. Click "Stop" to stop

---

### 2. MIDI Keyboard Panel

**Features:**
- **Instrument Selector** - Choose from 4 available instruments
- **Reconnect Button** - Reconnect MIDI keyboard hardware

**Available Instruments:**
- Piano (mdaPiano) - Acoustic grand piano
- Electric Piano (mdaEPiano) - Rhodes/Wurlitzer style
- JX10 Synth (mdaJX10) - Analog synthesizer
- DX10 FM Synth (mdaDX10) - FM synthesis

**Note:** Switching instruments requires reloading the Sushi configuration.

---

### 3. Recording Panel

**Features:**
- **Start Recording** - Begin recording audio output
- **Stop Recording** - Stop current recording
- **Status Indicator** - Shows "Recording" (red, pulsing) or "Not Recording" (gray)

**Note:** Requires wav_recorder plugin to be added to Sushi configuration.

---

### 4. Master Volume Panel

**Features:**
- **Master Volume Slider** - Control final output level (0-200%)
  - 0% = Silence
  - 100% = Unity gain
  - 200% = +6dB boost

**How to Use:**
- Drag slider to adjust master output level
- Value updates in real-time
- Changes apply immediately

---

### 5. Input 1 Effects Panel (Guitar/Mic)

**11 Effects Available:**

1. **Noise Gate** (Brickworks)
   - threshold, ratio, attack, release

2. **Compressor** (Brickworks)
   - threshold, ratio, attack, release

3. **3-Band EQ** (Brickworks)
   - freq_lo, freq_hi, gain_lo, gain_mid, gain_hi

4. **Amp Simulator** (mdaCombo VST)
   - Drive, treble, bass, output

5. **Overdrive** (Brickworks Drive)
   - drive, tone

6. **Chorus** (Brickworks)
   - rate, amount

7. **Flanger** (Brickworks)
   - rate, amount

8. **Phaser** (Brickworks)
   - rate, center frequency, depth

9. **Delay** (mdaDelay VST)
   - delay time, feedback, mix

10. **Reverb** (mdaAmbience VST)
    - room size, damping, mix

11. **Gain** (Brickworks)
    - gain (0.0 - 2.0)

**Effect Card Features:**
- **Toggle Switch** - Enable/disable effect (green = active)
- **Parameter Sliders** - Adjust effect settings in real-time
- **Value Display** - Shows current parameter value with units
- **Active Indicator** - Card border glows blue when effect is active

---

### 6. Input 2 Effects Panel (Tablet)

**7 Effects Available:**

1. **Noise Gate** (Brickworks)
2. **Overdrive** (Brickworks Drive)
3. **Chorus** (Brickworks)
4. **Delay** (mdaDelay VST)
5. **Reverb** (mdaAmbience VST)
6. **Tremolo** (Brickworks)
   - rate, amount
7. **Gain** (Brickworks)

---

## Usage Guide

### Starting a Jam Session

1. **Power On**
   - Sushi and Sushi UI start automatically on boot
   - Wait 30 seconds for all services to initialize

2. **Access UI**
   - Open browser to `http://10.0.0.166:5000`

3. **Load Backing Track**
   - Select track from dropdown (e.g., "rock_120bpm.wav")
   - Click "Load File"
   - Adjust playback volume (recommended: 70-80%)

4. **Connect MIDI Keyboard**
   - Click "Reconnect MIDI" if keyboard not responding
   - Test by playing some keys

5. **Enable Effects**
   - Scroll to Input 1 or Input 2 effects
   - Toggle effects ON (switch turns green)
   - Adjust parameters with sliders

6. **Start Playing**
   - Click "Play" in Playback panel
   - Play guitar, sing, or use MIDI keyboard
   - Adjust master volume as needed

### Effect Chain Examples

**Clean Guitar Sound:**
```
Noise Gate → EQ → Chorus → Reverb → Gain
```

**Heavy Guitar Sound:**
```
Noise Gate → Compressor → Amp Sim → Overdrive → Delay → Gain
```

**Vocal Processing:**
```
Noise Gate → Compressor → EQ → Reverb → Delay → Gain
```

**Experimental Sound:**
```
Noise Gate → Overdrive → Chorus → Flanger → Phaser → Delay → Reverb → Gain
```

### Saving Your Setup

Currently, parameter changes are NOT saved across restarts. To save a setup:

1. Note down all active effects and their parameters
2. Create a new config JSON file with these settings
3. Load the config by restarting Sushi with the new file

**Future Enhancement:** Preset save/load system in the UI

---

## Troubleshooting

### UI Not Loading

**Symptom:** Browser shows "Connection refused" or timeout

**Solutions:**
```bash
# Check if service is running
ssh mind@10.0.0.166
sudo systemctl status sushi-ui.service

# Restart service
sudo systemctl restart sushi-ui.service

# Check logs
sudo journalctl -u sushi-ui.service -n 50
```

### Effects Not Responding

**Symptom:** Toggling effects or changing parameters has no effect

**Solutions:**
```bash
# Check if Sushi is running
sudo systemctl status sushi

# Restart Sushi
sudo systemctl restart sushi
sleep 3
aconnect 16:0 128:0

# Restart UI
sudo systemctl restart sushi-ui
```

### MIDI Keyboard Not Working

**Symptom:** Keyboard plays no sound

**Solutions:**
1. Click "Reconnect MIDI" in UI
2. SSH to Pi and run: `aconnect 16:0 128:0`
3. Check connections: `aconnect -l`

### Playback Not Starting

**Symptom:** Click "Play" but no sound

**Possible Causes:**
- File not loaded properly
- Playback volume set to 0
- Master volume set to 0
- Sushi not running

**Solutions:**
1. Load file again
2. Check volume sliders
3. Restart Sushi
4. Check audio output connections

### High CPU Usage / Audio Glitches

**Symptom:** Crackling, dropouts, or stuttering audio

**Solutions:**
1. Disable some effects (reduce CPU load)
2. Use Brickworks plugins instead of VST2 (more efficient)
3. Check CPU usage: `top` or `htop`
4. Increase audio buffer size (edit Sushi config)

---

## Future Enhancements

### Phase 1: Preset Management (High Priority)

- [ ] Save current effect settings as presets
- [ ] Load presets from library
- [ ] Create preset browser/selector
- [ ] Export/import presets as JSON files

### Phase 2: Real-time Visualization (Medium Priority)

- [ ] Input level meters for Input 1 and Input 2
- [ ] Output level meter for master
- [ ] Waveform visualization for playback
- [ ] CPU usage meter

### Phase 3: Advanced Features (Low Priority)

- [ ] MIDI learn for CC parameter control
- [ ] Instrument switching without config reload
- [ ] Recording to WAV files with automatic naming
- [ ] Session history / undo functionality
- [ ] Mobile app (React Native / Flutter)

### Phase 4: Collaboration Features (Future)

- [ ] Multiple users controlling different tracks
- [ ] Remote jam sessions over network
- [ ] Real-time chat/messaging
- [ ] File sharing between users

---

## Technical Notes

### gRPC Communication

The UI communicates with Sushi using the `elkpy` library, which wraps the gRPC protocol defined in `sushi_rpc.proto`.

**Key Controllers Used:**
- `AudioGraphController` - Manage tracks and processors
- `ParameterController` - Get/set effect parameters
- `TransportController` - Control playback mode
- `MidiController` - MIDI routing (future)

### Caching Strategy

The backend caches processor IDs and parameter IDs to reduce gRPC calls:
- Processor cache populated on startup
- Parameter cache populated on first access
- Cache refreshed when errors occur

### Error Handling

All API endpoints return consistent error responses:
```json
{
  "success": false,
  "error": "Error message here"
}
```

Frontend displays alerts for errors and logs to console for debugging.

### Performance Considerations

- **Status Refresh:** Every 2 seconds (configurable in `app.js`)
- **Parameter Updates:** Immediate (no debouncing)
- **File Operations:** Synchronous (may block briefly)
- **Network Latency:** Typically < 50ms on local network

---

## Service Management

### Start UI
```bash
sudo systemctl start sushi-ui.service
```

### Stop UI
```bash
sudo systemctl stop sushi-ui.service
```

### Restart UI
```bash
sudo systemctl restart sushi-ui.service
```

### View Status
```bash
sudo systemctl status sushi-ui.service
```

### View Logs
```bash
# Last 50 lines
sudo journalctl -u sushi-ui.service -n 50

# Follow logs in real-time
sudo journalctl -u sushi-ui.service -f
```

### Disable Auto-Start
```bash
sudo systemctl disable sushi-ui.service
```

### Enable Auto-Start
```bash
sudo systemctl enable sushi-ui.service
```

---

## Development

### Running in Development Mode

```bash
cd /home/mind/sushi-ui
python3 sushi_ui_backend.py
```

Access at: `http://localhost:5000`

### Making Changes

1. Edit files locally
2. Upload via SCP:
```bash
scp sushi_ui_backend.py mind@10.0.0.166:/home/mind/sushi-ui/
scp static/index.html mind@10.0.0.166:/home/mind/sushi-ui/static/
scp static/app.js mind@10.0.0.166:/home/mind/sushi-ui/static/
```
3. Restart service:
```bash
ssh mind@10.0.0.166 "sudo systemctl restart sushi-ui.service"
```

### Adding New Effects

1. Update `production_config_v2.json` with new processor
2. Reload Sushi configuration
3. UI will automatically detect and display new effect
4. No code changes needed!

---

## Security Notes

**Current Setup:**
- No authentication
- No HTTPS/TLS
- Open to all network clients
- No rate limiting

**For Production Use:**
- Add HTTP basic auth
- Use reverse proxy (nginx) with TLS
- Restrict to specific IP addresses
- Add session management

---

## Credits

**Created by:** Claude (Anthropic)
**Date:** December 28, 2025
**Platform:** ElkOS v1.1.0 on Raspberry Pi 4
**Audio Engine:** Sushi by Elk Audio
**Plugins:** Brickworks (internal), MDA VST2

---

## Support & Contact

For issues or questions:
1. Check systemd logs: `sudo journalctl -u sushi-ui.service -f`
2. Check Sushi logs: `sudo journalctl -u sushi.service -f`
3. Verify network connectivity: `ping 10.0.0.166`
4. Review this documentation

---

**Version History:**

- **v1.0** (2025-12-28) - Initial release
  - Playback control
  - Effects management (18 effects)
  - MIDI reconnection
  - Recording controls
  - Master volume
  - Real-time status updates

---

**End of Documentation**
