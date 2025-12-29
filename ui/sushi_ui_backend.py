#!/usr/bin/env python3
"""
Sushi UI Backend - Flask REST API for controlling Sushi via gRPC
Hosted on Raspberry Pi to control the ElkOS jam station
"""
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from elkpy import sushicontroller as sushi
import subprocess
import os
import glob

app = Flask(__name__, static_folder='static')
CORS(app)

# Sushi gRPC connection
controller = sushi.SushiController()

# Soundfiles directory
SOUNDFILES_DIR = "/home/mind/soundfiles"
RECORDINGS_DIR = "/home/mind/recordings"

# Cache processor and parameter IDs
processor_cache = {}
parameter_cache = {}

def get_latest_recording():
    """Find the latest recording file in the recordings directory"""
    try:
        # Pattern matches: recording.wav, recording_1.wav, recording_2.wav, etc.
        recording_files = glob.glob(f"{RECORDINGS_DIR}/recording*.wav")

        if not recording_files:
            return None

        # Sort by modification time (newest first)
        recording_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)

        return recording_files[0]
    except Exception as e:
        print(f"Error finding latest recording: {e}")
        return None

def get_processor_id(name):
    """Get processor ID by name (cached)"""
    if name not in processor_cache:
        processors = controller.audio_graph.get_all_processors()
        for p in processors:
            processor_cache[p.name] = p.id
    return processor_cache.get(name)

def get_parameter_id(processor_id, param_name):
    """Get parameter ID by processor and parameter name"""
    cache_key = f"{processor_id}_{param_name}"
    if cache_key not in parameter_cache:
        params = controller.parameters.get_processor_parameters(processor_id)
        for p in params:
            key = f"{processor_id}_{p.name}"
            parameter_cache[key] = p.id
    return parameter_cache.get(cache_key)

def refresh_cache():
    """Refresh processor cache"""
    global processor_cache
    processor_cache = {}
    processors = controller.audio_graph.get_all_processors()
    for p in processors:
        processor_cache[p.name] = p.id

# Initialize cache
refresh_cache()

# ============================================================================
# SYSTEM / INFO
# ============================================================================

@app.route('/')
def index():
    """Serve the main UI page"""
    return send_from_directory('static', 'index.html')

@app.route('/api/system/info')
def system_info():
    """Get system information"""
    try:
        return jsonify({
            'success': True,
            'samplerate': controller.transport.get_samplerate(),
            'playing_mode': str(controller.transport.get_playing_mode()),
            'tempo': controller.transport.get_tempo()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# PLAYBACK (WAV STREAMER)
# ============================================================================

@app.route('/api/playback/files')
def get_wav_files():
    """List all available WAV files"""
    try:
        files = glob.glob(f"{SOUNDFILES_DIR}/*.wav")
        files = [os.path.basename(f) for f in files]
        return jsonify({'success': True, 'files': files})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/playback/status')
def playback_status():
    """Get current playback status"""
    try:
        proc_id = get_processor_id('backing_streamer')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'backing_streamer not found'}), 404

        # Get current file property
        props = controller.parameters.get_processor_properties(proc_id)
        file_prop_id = None
        for prop in props:
            if prop.name == 'file':
                file_prop_id = prop.id
                break

        current_file = ""
        if file_prop_id is not None:
            file_path = controller.parameters.get_property_value(proc_id, file_prop_id)
            current_file = os.path.basename(file_path)

        # Get playing parameter
        playing_param_id = get_parameter_id(proc_id, 'playing')
        playing = controller.parameters.get_parameter_value(proc_id, playing_param_id) if playing_param_id else 0.0

        # Get volume parameter
        volume_param_id = get_parameter_id(proc_id, 'volume')
        volume = controller.parameters.get_parameter_value(proc_id, volume_param_id) if volume_param_id else 1.0

        return jsonify({
            'success': True,
            'file': current_file,
            'playing': playing > 0.5,
            'volume': volume
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/playback/load', methods=['POST'])
def load_file():
    """Load a new WAV file"""
    try:
        data = request.json
        filename = data.get('file')
        if not filename:
            return jsonify({'success': False, 'error': 'No file specified'}), 400

        proc_id = get_processor_id('backing_streamer')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'backing_streamer not found'}), 404

        # Set file property
        props = controller.parameters.get_processor_properties(proc_id)
        file_prop_id = None
        for prop in props:
            if prop.name == 'file':
                file_prop_id = prop.id
                break

        if file_prop_id is None:
            return jsonify({'success': False, 'error': 'file property not found'}), 404

        file_path = f"{SOUNDFILES_DIR}/{filename}"
        controller.parameters.set_property_value(proc_id, file_prop_id, file_path)

        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/playback/play', methods=['POST'])
def play():
    """Start playback"""
    try:
        proc_id = get_processor_id('backing_streamer')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'backing_streamer not found'}), 404

        playing_param_id = get_parameter_id(proc_id, 'playing')
        if playing_param_id is None:
            return jsonify({'success': False, 'error': 'playing parameter not found'}), 404

        controller.parameters.set_parameter_value(proc_id, playing_param_id, 1.0)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/playback/stop', methods=['POST'])
def stop():
    """Stop playback"""
    try:
        proc_id = get_processor_id('backing_streamer')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'backing_streamer not found'}), 404

        playing_param_id = get_parameter_id(proc_id, 'playing')
        if playing_param_id is None:
            return jsonify({'success': False, 'error': 'playing parameter not found'}), 404

        controller.parameters.set_parameter_value(proc_id, playing_param_id, 0.0)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/playback/volume', methods=['POST'])
def set_playback_volume():
    """Set playback volume"""
    try:
        data = request.json
        volume = float(data.get('volume', 1.0))

        proc_id = get_processor_id('backing_streamer')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'backing_streamer not found'}), 404

        volume_param_id = get_parameter_id(proc_id, 'volume')
        if volume_param_id is None:
            return jsonify({'success': False, 'error': 'volume parameter not found'}), 404

        controller.parameters.set_parameter_value(proc_id, volume_param_id, volume)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/input1/volume', methods=['GET'])
def get_input1_volume():
    """Get input1 gain volume"""
    try:
        proc_id = get_processor_id('input1_gain')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'input1_gain not found'}), 404

        gain_param_id = get_parameter_id(proc_id, 'gain')
        if gain_param_id is None:
            return jsonify({'success': False, 'error': 'gain parameter not found'}), 404

        volume = controller.parameters.get_parameter_value(proc_id, gain_param_id)
        return jsonify({'success': True, 'volume': volume})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/input1/volume', methods=['POST'])
def set_input1_volume():
    """Set input1 gain volume"""
    try:
        data = request.json
        volume = float(data.get('volume', 1.0))

        proc_id = get_processor_id('input1_gain')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'input1_gain not found'}), 404

        gain_param_id = get_parameter_id(proc_id, 'gain')
        if gain_param_id is None:
            return jsonify({'success': False, 'error': 'gain parameter not found'}), 404

        controller.parameters.set_parameter_value(proc_id, gain_param_id, volume)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/input2/volume', methods=['GET'])
def get_input2_volume():
    """Get input2 gain volume"""
    try:
        proc_id = get_processor_id('input2_gain')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'input2_gain not found'}), 404

        gain_param_id = get_parameter_id(proc_id, 'gain')
        if gain_param_id is None:
            return jsonify({'success': False, 'error': 'gain parameter not found'}), 404

        volume = controller.parameters.get_parameter_value(proc_id, gain_param_id)
        return jsonify({'success': True, 'volume': volume})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/input2/volume', methods=['POST'])
def set_input2_volume():
    """Set input2 gain volume"""
    try:
        data = request.json
        volume = float(data.get('volume', 1.0))

        proc_id = get_processor_id('input2_gain')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'input2_gain not found'}), 404

        gain_param_id = get_parameter_id(proc_id, 'gain')
        if gain_param_id is None:
            return jsonify({'success': False, 'error': 'gain parameter not found'}), 404

        controller.parameters.set_parameter_value(proc_id, gain_param_id, volume)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/midi/volume', methods=['GET'])
def get_midi_volume():
    """Get MIDI master volume (from first available MIDI gain processor)"""
    try:
        # Try to get volume from piano gain as reference
        proc_id = get_processor_id('midi_piano_gain')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'midi_piano_gain not found'}), 404

        gain_param_id = get_parameter_id(proc_id, 'gain')
        if gain_param_id is None:
            return jsonify({'success': False, 'error': 'gain parameter not found'}), 404

        volume = controller.parameters.get_parameter_value(proc_id, gain_param_id)
        return jsonify({'success': True, 'volume': volume})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/midi/volume', methods=['POST'])
def set_midi_volume():
    """Set MIDI master volume for all instruments"""
    try:
        data = request.json
        volume = float(data.get('volume', 1.0))

        # Set volume for all 4 MIDI instrument gains
        midi_gains = ['midi_piano_gain', 'midi_epiano_gain', 'midi_jx10_gain', 'midi_dx10_gain']
        success_count = 0

        for gain_name in midi_gains:
            proc_id = get_processor_id(gain_name)
            if proc_id is not None:
                gain_param_id = get_parameter_id(proc_id, 'gain')
                if gain_param_id is not None:
                    controller.parameters.set_parameter_value(proc_id, gain_param_id, volume)
                    success_count += 1

        if success_count == 0:
            return jsonify({'success': False, 'error': 'No MIDI gain processors found'}), 404

        return jsonify({'success': True, 'processors_updated': success_count})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# EFFECTS (INPUT 1 & 2)
# ============================================================================

@app.route('/api/effects/<track>')
def get_effects(track):
    """Get all effects for a track (input1 or input2)"""
    try:
        track_prefix = f"{track}_"
        effects = []

        processors = controller.audio_graph.get_all_processors()
        for p in processors:
            if p.name.startswith(track_prefix):
                bypassed = controller.audio_graph.get_processor_bypass_state(p.id)

                # Get parameters
                params = controller.parameters.get_processor_parameters(p.id)
                param_list = []
                for param in params:
                    value = controller.parameters.get_parameter_value(p.id, param.id)
                    param_list.append({
                        'id': param.id,
                        'name': param.name,
                        'label': param.label,
                        'value': value,
                        'min': param.min_domain_value,
                        'max': param.max_domain_value,
                        'unit': param.unit
                    })

                effects.append({
                    'id': p.id,
                    'name': p.name,
                    'label': p.label,
                    'bypassed': bypassed,
                    'parameters': param_list
                })

        return jsonify({'success': True, 'effects': effects})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/effects/<track>/<processor>/bypass', methods=['POST'])
def set_bypass(track, processor):
    """Set bypass state for an effect"""
    try:
        data = request.json
        bypassed = data.get('bypassed', True)

        proc_id = get_processor_id(processor)
        if proc_id is None:
            return jsonify({'success': False, 'error': f'{processor} not found'}), 404

        controller.audio_graph.set_processor_bypass_state(proc_id, bypassed)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/effects/<track>/<processor>/parameter', methods=['POST'])
def set_parameter(track, processor):
    """Set parameter value for an effect"""
    try:
        data = request.json
        param_name = data.get('parameter')
        value = float(data.get('value'))

        proc_id = get_processor_id(processor)
        if proc_id is None:
            return jsonify({'success': False, 'error': f'{processor} not found'}), 404

        param_id = get_parameter_id(proc_id, param_name)
        if param_id is None:
            return jsonify({'success': False, 'error': f'Parameter {param_name} not found'}), 404

        controller.parameters.set_parameter_value(proc_id, param_id, value)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# MIDI
# ============================================================================

@app.route('/api/midi/status')
def midi_status():
    """Get MIDI connection status"""
    try:
        # Get list of MIDI ports
        result = subprocess.run(['aconnect', '-l'], capture_output=True, text=True)

        keyboard_port = None
        sushi_port = None
        connected = False

        # Parse output to find keyboard and sushi
        lines = result.stdout.split('\n')
        for i, line in enumerate(lines):
            if 'Keyboard' in line or 'keyboard' in line:
                # Extract port number from "client 24: 'Digital Keyboard'" format
                if 'client' in line:
                    parts = line.split()
                    # Find 'client' and take the next element
                    for j, part in enumerate(parts):
                        if part == 'client' and j + 1 < len(parts):
                            port_num = parts[j + 1].rstrip(':')
                            keyboard_port = f"{port_num}:0"
                            break
            elif 'Sushi' in line:
                # Extract port number from "client 128: 'Sushi'" format
                if 'client' in line:
                    parts = line.split()
                    for j, part in enumerate(parts):
                        if part == 'client' and j + 1 < len(parts):
                            port_num = parts[j + 1].rstrip(':')
                            sushi_port = f"{port_num}:0"
                            break

        # Check if they're connected by looking for "Connecting To" in aconnect -l output
        if keyboard_port and sushi_port:
            # Look for "Connecting To: <sushi_port>" after the keyboard port
            keyboard_found = False
            for i, line in enumerate(lines):
                if keyboard_port.split(':')[0] in line and 'Keyboard' in line:
                    keyboard_found = True
                elif keyboard_found and 'Connecting To:' in line:
                    # Check if it's connecting to Sushi
                    if sushi_port.split(':')[0] in line:
                        connected = True
                    break
                elif keyboard_found and 'client' in line:
                    # Moved to next client, no connection found
                    break

        return jsonify({
            'success': True,
            'keyboard_port': keyboard_port,
            'sushi_port': sushi_port,
            'connected': connected
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/midi/reconnect', methods=['POST'])
def reconnect_midi():
    """Reconnect MIDI keyboard using aconnect"""
    try:
        # First, get the actual keyboard port
        result = subprocess.run(['aconnect', '-l'], capture_output=True, text=True)

        keyboard_port = None
        sushi_port = None

        # Parse output to find keyboard and sushi ports
        lines = result.stdout.split('\n')
        for line in lines:
            if 'Keyboard' in line or 'keyboard' in line:
                # Extract port number from "client 24: 'Digital Keyboard'" format
                if 'client' in line:
                    parts = line.split()
                    for j, part in enumerate(parts):
                        if part == 'client' and j + 1 < len(parts):
                            port_num = parts[j + 1].rstrip(':')
                            keyboard_port = f"{port_num}:0"
                            break
            elif 'Sushi' in line:
                # Extract port number from "client 128: 'Sushi'" format
                if 'client' in line:
                    parts = line.split()
                    for j, part in enumerate(parts):
                        if part == 'client' and j + 1 < len(parts):
                            port_num = parts[j + 1].rstrip(':')
                            sushi_port = f"{port_num}:0"
                            break

        if not keyboard_port:
            return jsonify({'success': False, 'error': 'MIDI keyboard not found'}), 404

        if not sushi_port:
            return jsonify({'success': False, 'error': 'Sushi MIDI port not found'}), 404

        # Disconnect if already connected (ignore errors)
        subprocess.run(['aconnect', '-d', keyboard_port, sushi_port],
                       capture_output=True, text=True)

        # Connect keyboard to Sushi
        result = subprocess.run(['aconnect', keyboard_port, sushi_port],
                                capture_output=True, text=True)

        if result.returncode == 0:
            return jsonify({
                'success': True,
                'keyboard_port': keyboard_port,
                'sushi_port': sushi_port
            })
        else:
            return jsonify({'success': False, 'error': result.stderr}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/midi/instruments')
def get_instruments():
    """Get all available instruments and current active one"""
    try:
        instruments = [
            {'name': 'Piano', 'processor': 'piano_instrument'},
            {'name': 'Electric Piano', 'processor': 'epiano_instrument'},
            {'name': 'JX10 Synth', 'processor': 'jx10_instrument'},
            {'name': 'DX10 FM Synth', 'processor': 'dx10_instrument'}
        ]

        # Find which instrument is currently active (not bypassed)
        current_instrument = None
        for inst in instruments:
            proc_id = get_processor_id(inst['processor'])
            if proc_id is not None:
                bypassed = controller.audio_graph.get_processor_bypass_state(proc_id)
                if not bypassed:
                    current_instrument = inst['processor']
                    break

        return jsonify({
            'success': True,
            'current': current_instrument or 'piano_instrument',
            'instruments': instruments
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/midi/instruments/switch', methods=['POST'])
def switch_instrument():
    """Switch active MIDI instrument by bypassing all except selected"""
    try:
        data = request.json
        selected = data.get('processor')

        if not selected:
            return jsonify({'success': False, 'error': 'No processor specified'}), 400

        instruments = ['piano_instrument', 'epiano_instrument', 'jx10_instrument', 'dx10_instrument']

        if selected not in instruments:
            return jsonify({'success': False, 'error': 'Invalid instrument'}), 400

        # Bypass all instruments except the selected one
        for inst in instruments:
            proc_id = get_processor_id(inst)
            if proc_id is not None:
                should_bypass = (inst != selected)
                controller.audio_graph.set_processor_bypass_state(proc_id, should_bypass)

        return jsonify({
            'success': True,
            'active_instrument': selected
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/midi/programs')
def get_programs():
    """Get available programs (sounds) for the current active instrument"""
    try:
        # Find the currently active instrument
        instruments = ['piano_instrument', 'epiano_instrument', 'jx10_instrument', 'dx10_instrument']
        active_processor = None

        for inst in instruments:
            proc_id = get_processor_id(inst)
            if proc_id is not None:
                bypassed = controller.audio_graph.get_processor_bypass_state(proc_id)
                if not bypassed:
                    active_processor = inst
                    break

        if not active_processor:
            return jsonify({'success': False, 'error': 'No active instrument found'}), 404

        proc_id = get_processor_id(active_processor)
        if proc_id is None:
            return jsonify({'success': False, 'error': f'{active_processor} not found'}), 404

        # Get all available programs
        programs = controller.programs.get_processor_programs(proc_id)

        # Get current program
        current_program_id = controller.programs.get_processor_current_program(proc_id)

        # Format program list
        program_list = []
        for prog in programs:
            program_list.append({
                'id': prog.id,
                'name': prog.name
            })

        return jsonify({
            'success': True,
            'current_instrument': active_processor,
            'current_program': current_program_id,
            'programs': program_list
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/midi/programs/switch', methods=['POST'])
def switch_program():
    """Switch to a different program (sound) for the current active instrument"""
    try:
        data = request.json
        program_id = data.get('program_id')

        if program_id is None:
            return jsonify({'success': False, 'error': 'No program_id specified'}), 400

        # Find the currently active instrument
        instruments = ['piano_instrument', 'epiano_instrument', 'jx10_instrument', 'dx10_instrument']
        active_processor = None

        for inst in instruments:
            proc_id = get_processor_id(inst)
            if proc_id is not None:
                bypassed = controller.audio_graph.get_processor_bypass_state(proc_id)
                if not bypassed:
                    active_processor = inst
                    break

        if not active_processor:
            return jsonify({'success': False, 'error': 'No active instrument found'}), 404

        proc_id = get_processor_id(active_processor)
        if proc_id is None:
            return jsonify({'success': False, 'error': f'{active_processor} not found'}), 404

        # Set the program
        controller.programs.set_processor_program(proc_id, program_id)

        # Get the program name for confirmation
        programs = controller.programs.get_processor_programs(proc_id)
        program_name = None
        for prog in programs:
            if prog.id == program_id:
                program_name = prog.name
                break

        return jsonify({
            'success': True,
            'instrument': active_processor,
            'program_id': program_id,
            'program_name': program_name
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# RECORDING
# ============================================================================

@app.route('/api/recording/status')
def recording_status():
    """Get recording status"""
    try:
        proc_id = get_processor_id('master_recorder')
        if proc_id is None:
            return jsonify({
                'success': True,
                'recording': False,
                'available': False,
                'note': 'wav_recorder plugin not found'
            })

        # Get recording parameter
        record_param_id = get_parameter_id(proc_id, 'recording')
        if record_param_id is None:
            return jsonify({
                'success': True,
                'recording': False,
                'available': False
            })

        recording = controller.parameters.get_parameter_value(proc_id, record_param_id) > 0.5

        return jsonify({
            'success': True,
            'recording': recording,
            'available': True
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recording/start', methods=['POST'])
def start_recording():
    """Start recording"""
    try:
        proc_id = get_processor_id('master_recorder')
        if proc_id is None:
            return jsonify({
                'success': False,
                'error': 'wav_recorder plugin not found in configuration'
            }), 404

        record_param_id = get_parameter_id(proc_id, 'recording')
        if record_param_id is None:
            return jsonify({
                'success': False,
                'error': 'recording parameter not found'
            }), 404

        # Set recording parameter to 1.0 to start recording
        controller.parameters.set_parameter_value(proc_id, record_param_id, 1.0)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recording/stop', methods=['POST'])
def stop_recording():
    """Stop recording"""
    try:
        proc_id = get_processor_id('master_recorder')
        if proc_id is None:
            return jsonify({
                'success': False,
                'error': 'wav_recorder plugin not found in configuration'
            }), 404

        record_param_id = get_parameter_id(proc_id, 'recording')
        if record_param_id is None:
            return jsonify({
                'success': False,
                'error': 'recording parameter not found'
            }), 404

        # Set recording parameter to 0.0 to stop recording
        controller.parameters.set_parameter_value(proc_id, record_param_id, 0.0)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recording/info')
def recording_info():
    """Get info about the last recording"""
    try:
        recording_path = get_latest_recording()

        if not recording_path or not os.path.exists(recording_path):
            return jsonify({
                'success': True,
                'exists': False,
                'message': 'No recording found'
            })

        # Get file stats
        stat_info = os.stat(recording_path)
        file_size = stat_info.st_size
        modified_time = stat_info.st_mtime

        # Format file size
        if file_size < 1024:
            size_str = f"{file_size} B"
        elif file_size < 1024 * 1024:
            size_str = f"{file_size / 1024:.1f} KB"
        else:
            size_str = f"{file_size / (1024 * 1024):.1f} MB"

        from datetime import datetime
        modified_date = datetime.fromtimestamp(modified_time).strftime('%Y-%m-%d %H:%M:%S')

        return jsonify({
            'success': True,
            'exists': True,
            'size': file_size,
            'size_formatted': size_str,
            'modified': modified_date,
            'path': recording_path,
            'filename': os.path.basename(recording_path)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recording/download')
def download_recording():
    """Download the last recording"""
    try:
        recording_path = get_latest_recording()

        if not recording_path or not os.path.exists(recording_path):
            return jsonify({
                'success': False,
                'error': 'No recording found'
            }), 404

        from flask import send_file
        from datetime import datetime

        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        download_name = f"jam-recording-{timestamp}.wav"

        return send_file(
            recording_path,
            mimetype='audio/wav',
            as_attachment=True,
            download_name=download_name
        )
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# MASTER
# ============================================================================

@app.route('/api/master/volume')
def get_master_volume():
    """Get master volume"""
    try:
        proc_id = get_processor_id('master_gain')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'master_gain not found'}), 404

        gain_param_id = get_parameter_id(proc_id, 'gain')
        if gain_param_id is None:
            return jsonify({'success': False, 'error': 'gain parameter not found'}), 404

        volume = controller.parameters.get_parameter_value(proc_id, gain_param_id)
        return jsonify({'success': True, 'volume': volume})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/master/volume', methods=['POST'])
def set_master_volume():
    """Set master volume"""
    try:
        data = request.json
        volume = float(data.get('volume', 1.0))

        proc_id = get_processor_id('master_gain')
        if proc_id is None:
            return jsonify({'success': False, 'error': 'master_gain not found'}), 404

        gain_param_id = get_parameter_id(proc_id, 'gain')
        if gain_param_id is None:
            return jsonify({'success': False, 'error': 'gain parameter not found'}), 404

        controller.parameters.set_parameter_value(proc_id, gain_param_id, volume)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Run on all interfaces, port 5000
    app.run(host='0.0.0.0', port=5000, debug=False)
