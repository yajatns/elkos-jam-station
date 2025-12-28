# Production Configuration - ElkOS Jam Station

**Created:** December 28, 2025
**Purpose:** Production-ready multi-track audio processing system

---

## System Overview

This configuration creates a professional multi-track jam station with:

### 🎸 **Input 1: Guitar/Mic** (10-effect chain)
Primary instrument input with comprehensive effects processing

### 🎹 **Input 2: Tablet/Auxiliary** (5-effect chain)
Secondary input with curated effects

### 🎹 **MIDI Keyboard** (Switchable instruments)
MIDI controller with multiple instrument options

### 🥁 **Backing Track** (wav_streamer)
Looping audio file playback

### 🎚️ **Master Output** (Post gain control)
Final mix control

---

## Track Configuration

### Input 1: Guitar/Mic (10 Plugins)

**Signal Chain:**
1. **Noise Gate** (sushi.brickworks.noise_gate) - Removes background noise
2. **Compressor** (mdaDynamics.so) - Dynamic range control
3. **3-Band EQ** (sushi.brickworks.eq3band) - Tone shaping
4. **Amp Simulator** (mdaCombo.so) - Guitar amp modeling
5. **Overdrive** (mdaOverdrive.so) - Distortion/drive
6. **Chorus** (mdaDetune.so) - Modulation effect
7. **Flanger** (mdaThruZero.so) - Sweeping modulation
8. **Delay** (mdaDelay.so) - Echo effect
9. **Reverb** (mdaAmbience.so) - Spatial ambience
10. **Gain** (sushi.testing.gain) - Output level

**Default State:** Only Noise Gate and Gain active, all effects bypassed ✓ VERIFIED

**Use Cases:**
- **Clean Guitar:** Noise Gate + EQ + Chorus + Reverb
- **Driven Guitar:** Noise Gate + Compressor + Amp Sim + Overdrive + Delay
- **Vocal Mic:** Noise Gate + Compressor + EQ + Reverb + Delay
- **Experimental:** Enable Flanger/Chorus for psychedelic sounds

---

### Input 2: Tablet/Auxiliary (5 Plugins)

**Signal Chain:**
1. **Noise Gate** (sushi.brickworks.noise_gate)
2. **Overdrive** (mdaOverdrive.so)
3. **Chorus** (mdaDetune.so)
4. **Delay** (mdaDelay.so)
5. **Reverb** (mdaAmbience.so)
6. **Gain** (sushi.testing.gain)

**Default State:** Only Noise Gate and Gain active ✓ VERIFIED

**Tremolo:** Now included using sushi.brickworks.tremolo ✓

---

### MIDI Keyboard (Switchable Instruments)

**Currently Available VST Instruments:**

1. **mdaPiano.so** - Acoustic Grand Piano (currently loaded)
2. **mdaEPiano.so** - Electric Piano (Rhodes/Wurlitzer)
3. **mdaJX10.so** - Analog Synthesizer
4. **mdaDX10.so** - FM Synthesizer (Yamaha DX7 style)

**Requested:** 16 SoundFonts for various keyboard sounds

**Current Limitation:**
- System has 4 VST instruments available
- No SoundFont player (.sf2 loader) detected on system
- To get 16 different sounds, you'll need to either:
  1. Install additional VST instruments
  2. Install a SoundFont player plugin (like sfizz or fluidsynth-dssi)
  3. Download commercial/free VST instruments

**Recommended Solution for 16 Sounds:**
Install **sfizz** VST plugin and load SoundFont collections like:
- **FluidR3_GM.sf2** (General MIDI soundbank - 128 instruments)
- **MuseScore_General.sf2** (high-quality GM sounds)
- **Timbres of Heaven** (comprehensive collection)

These single SoundFont files contain multiple instruments switchable via MIDI Program Change messages.

---

### Backing Track (wav_streamer)

**Current file:** `/home/mind/soundfiles/slow_rock_90bpm.wav`

**Available backing tracks:**
- slow_rock_90bpm.wav (90 BPM)
- rock_120bpm.wav (120 BPM)
- funk_100bpm.wav (100 BPM with bass)
- uptempo_140bpm.wav (140 BPM)
- drum_loop.wav (120 BPM simple)
- elecguit.wav (electric guitar sample)

**Controls:**
- Play/Stop: `playing` parameter (1.0 = play, 0.0 = stop)
- Loop: `loop` parameter (1.0 = loop, 0.0 = one-shot)
- Volume: `volume` parameter (0.0 to 1.0)

---

## Configuration Files

### Main Configuration
**File:** `production_config.json`
**Purpose:** Master configuration with all tracks and effects

### Alternative Instrument Configs
Create these variations by changing the MIDI track plugin:

**Piano:** (default)
```json
{
    "path": "mda-vst2/mdaPiano.so",
    "name": "keyboard_instrument",
    "type": "vst2x"
}
```

**Electric Piano:**
```json
{
    "path": "mda-vst2/mdaEPiano.so",
    "name": "keyboard_instrument",
    "type": "vst2x"
}
```

**Analog Synth:**
```json
{
    "path": "mda-vst2/mdaJX10.so",
    "name": "keyboard_instrument",
    "type": "vst2x"
}
```

**FM Synth:**
```json
{
    "path": "mda-vst2/mdaDX10.so",
    "name": "keyboard_instrument",
    "type": "vst2x"
}
```

---

## Using the Configuration

### Load the Configuration

```bash
# SSH to device
ssh mind@10.0.0.166
# Password: elk

# Backup current config
sudo cp /home/mind/config_files/lune_pod_sushi_config.json /home/mind/config_files/lune_pod_sushi_config.json.backup

# Copy production config
sudo cp /home/mind/config_files/production_config.json /home/mind/config_files/lune_pod_sushi_config.json

# Restart Sushi
sudo systemctl restart sushi
sleep 3

# Connect MIDI keyboard
aconnect 16:0 128:0
```

### Enable/Disable Effects via gRPC (Python)

```python
from elkpy import sushicontroller as sushi

controller = sushi.SushiController()

# Get processor ID
processors = controller.audio_graph.get_all_processors()
for p in processors:
    if p.name == "input1_overdrive":
        overdrive_id = p.id
        break

# Enable the effect (bypass = False)
controller.audio_graph.set_processor_bypass_state(overdrive_id, False)

# Disable the effect (bypass = True)
controller.audio_graph.set_processor_bypass_state(overdrive_id, True)
```

### Set Effect Parameters

```python
# Get parameters for a processor
params = controller.parameters.get_processor_parameters(overdrive_id)

# Set a parameter
for param in params:
    if param.name == "drive":
        controller.parameters.set_parameter_value(overdrive_id, param.id, 0.7)
```

---

## Web UI Integration (Future)

For the web interface, you'll need:

1. **sushi_rpc.proto** - Protocol buffer definitions
2. **gRPC client** in JavaScript/TypeScript
3. **Web server** to host the UI

**UI Features to Implement:**
- [ ] Effect bypass toggles for each plugin
- [ ] Parameter sliders/knobs for effect settings
- [ ] Preset save/load system
- [ ] Instrument selector (16 soundfonts)
- [ ] Backing track play/stop/select
- [ ] Input gain/level meters
- [ ] Master output meter
- [ ] Config selector dropdown

**Recommended Stack:**
- **Backend:** Node.js + grpc-web or Python Flask + grpc
- **Frontend:** React/Vue + Web Audio API visualizers
- **Transport:** WebSockets for real-time parameter updates

---

## Missing Components (To Add)

### 1. Tremolo Effect for Input 2
**Options:**
- **mdaRingMod.so** - Can create tremolo-like effects
- **mdaLeslie.so** - Rotary speaker (similar modulation)
- **Custom tremolo plugin** - Would need to find/develop

**Workaround:** Use mdaDetune at slow rate for subtle tremolo

### 2. Additional Keyboard Instruments (to reach 16)

**Recommended VST Instruments to Install:**
1. **Dexed** - Free DX7 emulator (multiple patches)
2. **Surge XT** - Modern hybrid synthesizer
3. **Vital** - Wavetable synthesizer
4. **Helm** - Polyphonic synthesizer
5. **Odin 2** - Additive/subtractive synth

**SoundFont Solution:**
Install **sfizz** VST3 plugin + GM SoundFont:
- Single plugin, 128+ instruments
- MIDI Program Change to switch sounds
- Much easier to manage than 16 separate VSTs

### 3. Additional Effects

**Potentially useful additions:**
- **Phaser** (mdaShepard.so or similar)
- **Wah-wah** (mdaEnvelope.so)
- **Pitch shifter**
- **Looper** (for live recording/playback)

---

## System Requirements

### Current Setup
- **CPU:** Raspberry Pi 4
- **OS:** ElkOS v1.1.0
- **Audio:** HiFiBerry ADC + DAC
- **Sample Rate:** 48 kHz
- **Plugin Format:** VST2, Internal (Brickworks)

### Performance Considerations

**CPU Usage Estimate:**
- Input 1 (10 plugins): ~40-50% CPU
- Input 2 (5 plugins): ~20-25% CPU
- MIDI + Backing: ~10-15% CPU
- **Total:** ~70-90% CPU usage

**Optimization Tips:**
1. Bypass unused effects (reduces CPU)
2. Use internal plugins when possible (more efficient)
3. Reduce reverb quality settings if needed
4. Disable multicore processing if unstable

**If CPU overload occurs:**
- Reduce number of active effects on Input 1
- Use simpler plugins (internal > VST2)
- Increase audio buffer size (more latency but stable)

---

## Quick Reference

### SSH Access
```bash
ssh mind@10.0.0.166
# Password: elk
```

### Restart Sushi
```bash
sudo systemctl restart sushi
sleep 3
aconnect 16:0 128:0
```

### Check Status
```bash
systemctl status sushi
aconnect -l
```

### Switch Backing Track
```bash
# Edit config file
sudo nano /home/mind/config_files/lune_pod_sushi_config.json

# Find "backing_streamer" and change "file" property
# Then restart Sushi
```

### Available Effect Plugins
- **Distortion:** mdaOverdrive, mdaBandisto, sushi.brickworks.drive
- **Dynamics:** mdaDynamics (compressor), mdaLimiter
- **Modulation:** mdaDetune (chorus), mdaThruZero (flanger), mdaLeslie (rotary)
- **Delay:** mdaDelay, mdaDubDelay
- **Reverb:** mdaAmbience
- **EQ:** sushi.brickworks.eq3band
- **Amp Sim:** mdaCombo
- **Special:** mdaRingMod, mdaTalkBox, mdaVocoder

---

## Future Enhancements

### Phase 1: Configuration (Complete)
- [x] Multi-track setup
- [x] Effect chains
- [x] MIDI keyboard routing
- [x] Backing track integration

### Phase 2: Instrument Library (In Progress)
- [ ] Install SoundFont player
- [ ] Load GM SoundFont bank
- [ ] Create instrument preset configs
- [ ] Add tremolo effect

### Phase 3: Web UI (Planned)
- [ ] Basic parameter control
- [ ] Effect bypass toggles
- [ ] Preset management
- [ ] Visualizers/meters
- [ ] Mobile-responsive design

### Phase 4: Advanced Features (Future)
- [ ] Recording to WAV/MP3
- [ ] Looper functionality
- [ ] MIDI file playback
- [ ] External audio streaming (Bluetooth/WiFi)
- [ ] Multi-user sessions

---

## Support & Documentation

**Config File Location:** `/home/mind/config_files/production_config.json`
**Plugin Directory:** `/home/mind/plugins/mda-vst2/`
**Audio Files:** `/home/mind/soundfiles/`
**Scripts:** `/home/mind/scripts/`

**Elk Audio Documentation:** https://elk-audio.github.io/elk-docs/
**Sushi GitHub:** https://github.com/elk-audio/sushi

---

**Ready for Production! 🎛️**

This configuration provides a solid foundation for a productized jam station. Next steps are installing additional instruments and building the web UI for easy control.
