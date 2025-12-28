# Complete Brickworks Internal Plugins Reference

**Source:** [Elk Audio Sushi Documentation](https://elk-audio.github.io/elk-docs/html/sushi/sushi_internal_plugins.html)

All Brickworks plugins are accessed with the UID format: `sushi.brickworks.<plugin_name>`

---

## 🎛️ Modulation Effects

### Tremolo
**UID:** `sushi.brickworks.tremolo`
**Description:** Tremolo with variable speed and amount (amplitude modulation)
**Parameters:**
- Rate: 1.0-20.0 Hz
- Amount/Depth: 0.0-1.0

### Vibrato
**UID:** `sushi.brickworks.vibrato`
**Description:** Pitch modulation effect
**Parameters:**
- Rate: 2.0-10.0 Hz
- Amount: 0.0-1.0

### Chorus
**UID:** `sushi.brickworks.chorus`
**Description:** Chorus with variable rate and amount
**Parameters:**
- Rate: 0.01-2.0 Hz
- Amount/Intensity: 0.0-1.0

### Flanger
**UID:** `sushi.brickworks.flanger`
**Description:** Flanger with variable rate and amount
**Parameters:**
- Rate: 0.01-2.0 Hz
- Amount: 0.0-1.0

### Phaser
**UID:** `sushi.brickworks.phaser`
**Description:** Phaser containing 4 1st-order allpass filters modulated by sinusoidal LFO
**Parameters:**
- Rate: LFO modulation rate
- Center Frequency: Base frequency
- Modulation Depth: Amount of sweeping

---

## 🎸 Distortion/Drive Effects

### Distortion
**UID:** `sushi.brickworks.dist`
**Description:** Distortion effect
**Parameters:**
- Drive/Gain
- Output Level

### Drive
**UID:** `sushi.brickworks.drive`
**Description:** Overdrive/drive effect
**Parameters:**
- Drive amount
- Tone

### Fuzz
**UID:** `sushi.brickworks.fuzz`
**Description:** Fuzz distortion
**Parameters:**
- Fuzz amount
- Mix

### Saturation
**UID:** `sushi.brickworks.satur`
**Description:** Soft saturation/tape-style distortion
**Parameters:**
- Saturation amount

---

## 🎚️ Dynamics Processing

### Compressor
**UID:** `sushi.brickworks.compressor`
**Description:** Dynamic range compressor
**Parameters:**
- Threshold
- Ratio
- Attack
- Release

### Noise Gate
**UID:** `sushi.brickworks.noise_gate`
**Description:** Noise gate for removing unwanted background noise
**Parameters:**
- Threshold
- Ratio
- Attack
- Release

---

## 🎛️ Filtering & EQ

### 3-Band EQ
**UID:** `sushi.brickworks.eq3band`
**Description:** Three-band equalizer (Low/Mid/High)
**Parameters:**
- freq_lo: Low band frequency cutoff
- freq_hi: High band frequency cutoff
- gain_lo: Low band gain
- gain_mid: Mid band gain
- gain_hi: High band gain

### Multifilter
**UID:** `sushi.brickworks.multifilter`
**Description:** Multi-mode filter
**Parameters:**
- Cutoff frequency
- Resonance
- Filter type/mode

### Highpass Filter
**UID:** `sushi.brickworks.hp`
**Description:** Highpass filter
**Parameters:**
- Cutoff frequency
- Slope/order

### Notch Filter
**UID:** `sushi.brickworks.notch`
**Description:** Notch/band-reject filter
**Parameters:**
- Center frequency
- Q/bandwidth

---

## 🎵 Delay & Modulation

### Comb Delay
**UID:** `sushi.brickworks.comb`
**Description:** Comb filter/delay
**Parameters:**
- Delay time
- Feedback
- Mix

---

## 🎹 Instruments

### Simple Synth
**UID:** `sushi.brickworks.simple_synth`
**Description:** Simple monophonic synthesizer
**Parameters:**
- Waveform
- Filter cutoff
- Envelope settings

---

## 🔧 Utility

### Gain
**UID:** `sushi.testing.gain`
**Description:** Simple gain/volume control
**Parameters:**
- gain: 0.0-2.0 (0.0 = silence, 1.0 = unity, 2.0 = +6dB)

### Wav Streamer
**UID:** `sushi.testing.wav_streamer`
**Description:** WAV file playback with looping
**Properties:**
- file: Path to WAV file
**Parameters:**
- playing: 1.0 = play, 0.0 = stop
- loop: 1.0 = loop, 0.0 = one-shot
- volume: 0.0-1.0
- playback_speed: Speed multiplier

### Bitcrusher
**UID:** `sushi.brickworks.bitcrush`
**Description:** Bit depth reduction and sample rate reduction
**Parameters:**
- Bit depth
- Sample rate

---

## 📋 Updated Production Config

Based on the complete plugin list, here's what's now available:

### Input 1 (Guitar/Mic) - 11 Plugins:
1. **Noise Gate** (Brickworks) ✓
2. **Compressor** (Brickworks) ✓
3. **3-Band EQ** (Brickworks) ✓
4. **Amp Simulator** (mdaCombo VST) ✓
5. **Overdrive/Drive** (Brickworks) ✓
6. **Chorus** (Brickworks) ✓
7. **Flanger** (Brickworks) ✓
8. **Phaser** (Brickworks) ✓
9. **Delay** (mdaDelay VST) ✓
10. **Reverb** (mdaAmbience VST) ✓
11. **Gain** (Brickworks) ✓

### Input 2 (Tablet) - 7 Plugins:
1. **Noise Gate** (Brickworks) ✓
2. **Overdrive** (Brickworks) ✓
3. **Chorus** (Brickworks) ✓
4. **Delay** (mdaDelay VST) ✓
5. **Reverb** (mdaAmbience VST) ✓
6. **Tremolo** (Brickworks) ✓ **← Now Available!**
7. **Gain** (Brickworks) ✓

---

## ✅ All Requested Effects Now Included!

Your requested effects for Input 2:
- ✅ **Overdrive** - `sushi.brickworks.drive`
- ✅ **Reverb** - `mdaAmbience.so` (VST)
- ✅ **Delay** - `mdaDelay.so` (VST)
- ✅ **Chorus** - `sushi.brickworks.chorus`
- ✅ **Tremolo** - `sushi.brickworks.tremolo`

Plus bonus Noise Gate and Gain!

---

## 💡 Additional Effects You Could Add

Since Brickworks has even more effects, you could enhance your setup with:

**For Guitar/Mic (Input 1):**
- **Vibrato** - Add pitch modulation
- **Fuzz** - For heavier distortion than overdrive
- **Saturation** - Warm tape-style distortion
- **Multifilter** - Sweepable filter (wah-wah style)
- **Bitcrusher** - Lo-fi/8-bit effects

**For Creative Effects:**
- **Comb Filter** - Unique metallic sounds
- **Notch Filter** - Frequency removal for special effects

---

## 🎯 Performance Advantages

**Why Brickworks plugins are better:**
1. **Lower CPU usage** - Optimized for real-time embedded systems
2. **Better parameter smoothing** - No zipper noise when adjusting
3. **Consistent behavior** - All plugins designed to work together
4. **Real-time safe** - No audio dropouts or glitches
5. **Lower latency** - Direct integration with Sushi

---

## 🚀 Ready for Production!

The updated config (`production_config_v2.json`) now uses:
- **Brickworks plugins** wherever possible (modulation, dynamics, EQ, distortion)
- **MDA VST plugins** only for reverb and delay (not yet in Brickworks)
- All requested effects including **tremolo** ✓

This gives you the best balance of features and performance!

---

**Sources:**
- [Elk Audio Sushi Internal Plugins Documentation](https://elk-audio.github.io/elk-docs/html/sushi/sushi_internal_plugins.html)
- [Sushi GitHub Repository](https://github.com/elk-audio/sushi)
- [Orastron Brickworks DSP Library](https://www.dangelo.audio/) (original Brickworks framework)
