# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-12-28

### Added

#### Audio Configuration
- Production config with 4 audio tracks (Guitar/Mic, Tablet, MIDI Keyboard, Backing Track)
- 18 audio effects across 2 input channels
- Input 1: 11-effect chain (noise gate, compressor, EQ, amp sim, overdrive, chorus, flanger, phaser, delay, reverb, gain)
- Input 2: 7-effect chain (noise gate, overdrive, chorus, delay, reverb, tremolo, gain)
- MIDI keyboard support with 4 instrument options (Piano, EPiano, JX10, DX10)
- Backing track playback with looping support
- Master output gain control
- All effects bypassed by default except noise gates and gains

#### Web UI
- Flask backend server with REST API
- Real-time effect parameter control
- Toggle effects on/off with visual feedback
- Backing track selection and playback control
- Volume control for playback and master output
- MIDI keyboard reconnection button
- Recording controls (start/stop)
- Responsive web design for desktop, tablet, and mobile
- Status indicators with auto-refresh (2-second intervals)
- Modern gradient UI with dark theme

#### API Endpoints
- System info endpoint
- Playback control (files, status, load, play, stop, volume)
- Effects control (get effects, bypass, set parameters)
- MIDI control (reconnect, instruments)
- Recording control (status, start, stop)
- Master volume control (get, set)

#### Documentation
- Complete UI documentation (50+ pages)
- Quick reference guide
- Production setup documentation
- Brickworks plugin reference
- API reference with examples
- Troubleshooting guide
- Installation instructions

#### Scripts
- UI setup script for automated installation
- Config verification script
- Systemd service file for auto-start

#### Configuration
- gRPC protocol definitions (sushi_rpc.proto)
- Production config v2 with Brickworks plugins
- Legacy production config for reference

### Technical Details
- Python 3.12+ with Flask 3.1.0 and Flask-CORS
- elkpy 1.0.0 for Sushi gRPC communication
- Vanilla JavaScript frontend (no framework dependencies)
- HTML5 and CSS3 with modern design
- Systemd service integration
- Real-time parameter updates via gRPC

### Performance
- Typical CPU usage: 70-90% (Raspberry Pi 4)
- Sample rate: 48 kHz
- Latency: < 10ms
- Supports 2-channel stereo input/output

## [Unreleased]

### Planned Features
- Preset save/load system
- Real-time audio meters and visualization
- MIDI learn for CC parameter control
- Instrument switching without config reload
- Recording with automatic file naming
- Session history / undo functionality
- Mobile app version

---

**Note:** Version 1.0.0 represents the initial production-ready release of the ElkOS Jam Station.
