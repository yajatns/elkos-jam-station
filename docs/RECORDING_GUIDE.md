# Recording Guide - ElkOS Jam Station

**Updated:** December 28, 2025

## Overview

The ElkOS Jam Station now includes full recording functionality using Sushi's built-in `wav_writer` plugin.

---

## How It Works

### Plugin Used
**UID:** `sushi.testing.wav_writer`
**Location:** Master post-track (records final mixed output)

### What Gets Recorded
- **All tracks mixed together**: Guitar/Mic, Tablet/Keys, MIDI Keyboard, Backing Track
- **All active effects applied**: Whatever you hear is what gets recorded
- **Master volume applied**: Recording level matches master output

---

## Using the Recording Feature

### Via Web UI

1. **Open UI:** `http://10.0.0.166:5000`
2. **Navigate to Recording panel** (upper right)
3. **Click "Start Recording"** button (turns red, status shows "Recording")
4. **Play your music** (all tracks are being recorded)
5. **Click "Stop Recording"** button when done
6. **File saved:** `/home/mind/recordings/recording.wav`

### Status Indicators

- **"Ready"** (gray) - Recording available, not currently recording
- **"Recording"** (red, pulsing) - Currently recording to file
- **"Not Available"** (gray) - Plugin not loaded (shouldn't happen now)

---

## Via API

### Start Recording
```bash
curl -X POST http://10.0.0.166:5000/api/recording/start
```

**Response:**
```json
{"success": true}
```

### Stop Recording
```bash
curl -X POST http://10.0.0.166:5000/api/recording/stop
```

**Response:**
```json
{"success": true}
```

### Check Status
```bash
curl http://10.0.0.166:5000/api/recording/status
```

**Response (not recording):**
```json
{
  "available": true,
  "recording": false,
  "success": true
}
```

**Response (recording):**
```json
{
  "available": true,
  "recording": true,
  "success": true
}
```

---

## File Details

### Output File
**Location:** `/home/mind/recordings/recording.wav`

**Format:**
- **Sample Rate:** 48 kHz
- **Bit Depth:** 16-bit (or 24-bit, depending on Sushi config)
- **Channels:** Stereo (2 channels)
- **Format:** WAV (PCM)

### File Naming

Currently, all recordings overwrite `recording.wav`. To preserve recordings:

**Option 1: Rename after recording (SSH)**
```bash
ssh mind@10.0.0.166
cd /home/mind/recordings
mv recording.wav "my-jam-$(date +%Y%m%d-%H%M%S).wav"
```

**Option 2: Rename after recording (via SCP)**
```bash
scp mind@10.0.0.166:/home/mind/recordings/recording.wav ./my-jam.wav
```

**Option 3: Copy before next recording**
```bash
ssh mind@10.0.0.166 "cp /home/mind/recordings/recording.wav /home/mind/recordings/jam-backup-$(date +%s).wav"
```

---

## Technical Details

### Plugin Configuration

**In `production_config_v2.json`:**
```json
{
  "uid": "sushi.testing.wav_writer",
  "name": "master_recorder",
  "type": "internal"
}
```

**Initial State:**
```json
{
  "processor": "master_recorder",
  "bypassed": false,
  "properties": {
    "destination_file": "/home/mind/recordings/recording"
  },
  "parameters": {
    "recording": 0.0,
    "write_speed": 1.0
  }
}
```

### Parameters

**`recording`** (0.0 or 1.0)
- `0.0` = Not recording
- `1.0` = Recording active

**`write_speed`** (0.5 to 4.0 seconds)
- How often audio data flushes to disk
- Default: `1.0` (every 1 second)
- Lower = more frequent writes (safer but more disk I/O)
- Higher = less frequent writes (better performance)

### Properties

**`destination_file`** (string)
- Path and filename for output
- Plugin automatically appends `.wav` extension
- Example: `/home/mind/recordings/recording` → `recording.wav`

---

## Accessing Recordings

### Via SSH
```bash
ssh mind@10.0.0.166
cd /home/mind/recordings
ls -lh
```

### Download via SCP
```bash
scp mind@10.0.0.166:/home/mind/recordings/recording.wav ./
```

### Play on Pi (if speakers connected)
```bash
ssh mind@10.0.0.166
aplay /home/mind/recordings/recording.wav
```

---

## Troubleshooting

### Recording Button Shows Error

**Error:** "wav_recorder plugin not found in configuration"

**Solution:**
1. Check config has `sushi.testing.wav_writer` in post_track
2. Restart Sushi: `sudo systemctl restart sushi`
3. Refresh browser

### No File Created

**Possible Causes:**
- Didn't click "Stop Recording" (file only finalized on stop)
- Directory doesn't exist
- Permission issues

**Solution:**
```bash
ssh mind@10.0.0.166
mkdir -p /home/mind/recordings
chmod 755 /home/mind/recordings
```

### File Size 0 Bytes

**Cause:** Recording was stopped immediately after starting

**Solution:** Record for at least 1-2 seconds before stopping

### Recording Status Stuck on "Recording"

**Cause:** UI lost sync with backend

**Solution:**
1. Refresh browser page
2. Click "Stop Recording" again
3. Check status via API: `curl http://10.0.0.166:5000/api/recording/status`

---

## Tips & Best Practices

### Before Recording

1. **Test levels** - Play through your setup first
2. **Adjust master volume** - Make sure output level is good
3. **Enable desired effects** - What you hear is what records
4. **Load backing track** - If using one

### During Recording

1. **Monitor status** - Check "Recording" indicator is red/pulsing
2. **Don't close UI** - Keep browser tab open
3. **Avoid system operations** - Don't restart services during recording

### After Recording

1. **Stop recording cleanly** - Click "Stop Recording" button
2. **Verify file exists** - Check `/home/mind/recordings/recording.wav`
3. **Rename/backup immediately** - Before next recording session
4. **Listen back** - Download and review the recording

### Multiple Takes

To record multiple sessions without overwriting:

```bash
# Before each new recording, backup previous one
ssh mind@10.0.0.166 "mv /home/mind/recordings/recording.wav /home/mind/recordings/take-$(date +%s).wav"
```

Or set up a script to auto-rename after each recording.

---

## Future Enhancements

Potential improvements for recording feature:

- [ ] Auto-generate timestamped filenames
- [ ] Recording duration display
- [ ] List and playback previous recordings from UI
- [ ] Delete recordings from UI
- [ ] Recording level meter
- [ ] Set recording destination from UI
- [ ] Recording format options (WAV, MP3, FLAC)
- [ ] Multi-track recording (individual track recording)

---

## Limitations

1. **Single file** - Only one `recording.wav` at a time
2. **No automatic naming** - Files get overwritten
3. **No UI file management** - Must use SSH to manage files
4. **Fixed format** - WAV only, no compression
5. **Master output only** - Can't record individual tracks separately
6. **No recording duration limit** - Will record until disk full

---

## Examples

### Quick Recording Session
```bash
# Start UI
open http://10.0.0.166:5000

# Load backing track, enable effects, adjust levels
# Click "Start Recording"
# Play for 3 minutes
# Click "Stop Recording"

# Download the recording
scp mind@10.0.0.166:/home/mind/recordings/recording.wav ./my-jam.wav
```

### Automated Recording via API
```bash
#!/bin/bash
# Record 60 seconds of audio

echo "Starting recording..."
curl -X POST http://10.0.0.166:5000/api/recording/start

sleep 60

echo "Stopping recording..."
curl -X POST http://10.0.0.166:5000/api/recording/stop

echo "Downloading..."
scp mind@10.0.0.166:/home/mind/recordings/recording.wav ./recording-$(date +%s).wav

echo "Done!"
```

---

## Support

For issues with recording:

1. Check Sushi logs: `sudo journalctl -u sushi -n 50`
2. Check UI logs: `sudo journalctl -u sushi-ui -n 50`
3. Verify plugin loaded: Check for `master_recorder` in processor list
4. Test API directly: `curl http://10.0.0.166:5000/api/recording/status`

---

**Happy Recording! 🎵**
