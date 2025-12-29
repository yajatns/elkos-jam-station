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

## [1.1.0] - 2025-12-29

### Added

#### Volume Controls
- Individual volume controls for all audio sources:
  - Input 1 (Guitar/Mic): -40 dB to +12 dB range
  - Input 2 (Tablet/Keys): -40 dB to +12 dB range
  - MIDI Keyboard (Master): -40 dB to +12 dB range for all 4 instruments
  - Backing Track: 0% to 100% volume control (existing)
  - Master Output: 0% to 200% volume control (existing)
- Real-time volume adjustment via web UI sliders
- Proper decibel (dB) scaling for input gains
- Volume state persistence through Sushi configuration

#### UI Redesign
- Complete UI overhaul with Tailwind CSS framework
- Modern card-based layout replacing cramped single-row design
- Responsive grid system:
  - Desktop (>1024px): 3-column layout
  - Tablet (768px-1024px): 2-column layout
  - Mobile (<768px): Single-column stacked layout
- Inter font from Google Fonts for modern typography
- Preserved cyan theme (#00d4ff) with enhanced visual hierarchy
- Smooth animations for panel collapse/expand
- Touch-friendly controls for mobile devices
- Better screen utilization on all device sizes

#### Backend Enhancements
- 6 new REST API endpoints:
  - `GET/POST /api/input1/volume` - Guitar/Mic volume control
  - `GET/POST /api/input2/volume` - Tablet/Keys volume control
  - `GET/POST /api/midi/volume` - MIDI keyboard master volume
- Volume parameter validation and error handling
- Support for decibel-based gain parameters

#### Configuration Updates
- Added MIDI gain processors for all 4 MIDI instrument tracks:
  - `midi_piano_gain` for Piano track
  - `midi_epiano_gain` for Electric Piano track
  - `midi_jx10_gain` for JX10 Synthesizer track
  - `midi_dx10_gain` for DX10 FM Synthesizer track
- Unified volume control across all MIDI instruments
- Default gain values set to 0 dB (unity gain)

### Changed
- Volume sliders now display in dB for inputs and MIDI (more accurate)
- Panel headers now use collapsible arrow indicators
- Effects modal uses Tailwind 'hidden' class for better performance
- Improved mobile touch targets (minimum 44x44px)

### Fixed
- Input volume controls were barely noticeable (1-2 dB range)
  - Now properly scaled to -40 dB to +12 dB range
- Input2 starting at 0.0 gain causing silence
  - Now defaults to 0 dB (unity gain)
- Font rendering inconsistency across devices
  - Now uses web-safe Inter font family

### Technical Details
- Tailwind CSS 3.x via CDN with custom configuration
- Custom color palette preserved (elk-cyan, elk-green, elk-pink)
- Google Fonts integration for Inter typeface
- JavaScript volume handlers updated for dB display
- Parameter range validation in backend

## [Unreleased]

### Planned Features
- Preset save/load system
- Real-time audio meters and visualization
- MIDI learn for CC parameter control
- Instrument switching without config reload
- Recording with automatic file naming
- Session history / undo functionality
- Native mobile app version

---

**Note:** Version 1.1.0 adds comprehensive volume controls and modern responsive UI design.
