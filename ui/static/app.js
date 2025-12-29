// API base URL - adjust if hosting on different port
const API_BASE = window.location.origin;

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('ElkOS Jam Station UI loaded');

    // Initialize all controls
    initPlayback();
    initMaster();
    initEffects();
    initMidi();

    // Load initial volume values
    loadInput1Volume();
    loadInput2Volume();
    loadMidiVolume();

    // Set up event listeners
    document.getElementById('playback-volume').addEventListener('input', (e) => {
        const value = parseFloat(e.target.value);
        document.getElementById('playback-volume-value').textContent = Math.round(value * 100) + '%';
        setPlaybackVolume(value);
    });

    document.getElementById('master-volume-slider').addEventListener('input', (e) => {
        const value = parseFloat(e.target.value);
        document.getElementById('master-volume-value').textContent = Math.round(value * 100) + '%';
        setMasterVolume(value);
    });

    // Input1 volume control (dB)
    document.getElementById('input1-volume').addEventListener('input', (e) => {
        const value = parseFloat(e.target.value);
        document.getElementById('input1-volume-value').textContent = value.toFixed(1) + ' dB';
        setInput1Volume(value);
    });

    // Input2 volume control (dB)
    document.getElementById('input2-volume').addEventListener('input', (e) => {
        const value = parseFloat(e.target.value);
        document.getElementById('input2-volume-value').textContent = value.toFixed(1) + ' dB';
        setInput2Volume(value);
    });

    // MIDI volume control (dB)
    document.getElementById('midi-volume').addEventListener('input', (e) => {
        const value = parseFloat(e.target.value);
        document.getElementById('midi-volume-value').textContent = value.toFixed(1) + ' dB';
        setMidiVolume(value);
    });

    // Prevent file select from being reset while user is interacting
    const fileSelect = document.getElementById('file-select');
    fileSelect.addEventListener('focus', () => {
        fileSelectInteracting = true;
        console.log('File select focused - blocking auto-refresh');
    });
    fileSelect.addEventListener('mousedown', () => {
        fileSelectInteracting = true;
        console.log('File select mousedown - blocking auto-refresh');
    });
    fileSelect.addEventListener('change', () => {
        console.log('File select changed to:', fileSelect.value);
        // Keep flag true longer to allow user to click Load button
        setTimeout(() => {
            fileSelectInteracting = false;
            console.log('File select interaction timeout - allowing auto-refresh');
        }, 3000);
    });
    fileSelect.addEventListener('blur', () => {
        // Only reset if blur happens without a recent change
        setTimeout(() => {
            fileSelectInteracting = false;
            console.log('File select blur - allowing auto-refresh');
        }, 500);
    });

    // Refresh status every 2 seconds
    setInterval(refreshStatus, 2000);
});

// ============================================================================
// PLAYBACK FUNCTIONS
// ============================================================================

async function initPlayback() {
    try {
        // Load file list
        const response = await fetch(`${API_BASE}/api/playback/files`);
        const data = await response.json();

        if (data.success) {
            const select = document.getElementById('file-select');
            select.innerHTML = '';
            data.files.forEach(file => {
                const option = document.createElement('option');
                option.value = file;
                option.textContent = file;
                select.appendChild(option);
            });
        }

        // Get current status
        await refreshPlaybackStatus();
    } catch (error) {
        console.error('Error initializing playback:', error);
    }
}

// Track if user is interacting with file select
let fileSelectInteracting = false;

async function refreshPlaybackStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/playback/status`);
        const data = await response.json();

        if (data.success) {
            // Update status display
            const statusEl = document.getElementById('playback-status');
            if (data.playing) {
                statusEl.textContent = 'Playing';
                statusEl.className = 'status playing';
            } else {
                statusEl.textContent = 'Stopped';
                statusEl.className = 'status stopped';
            }

            // Update volume slider
            const volumeSlider = document.getElementById('playback-volume');
            volumeSlider.value = data.volume;
            document.getElementById('playback-volume-value').textContent = Math.round(data.volume * 100) + '%';

            // Update file select only if user is not interacting with it
            const fileSelect = document.getElementById('file-select');
            if (data.file && !fileSelectInteracting) {
                for (let i = 0; i < fileSelect.options.length; i++) {
                    if (fileSelect.options[i].value === data.file) {
                        if (fileSelect.selectedIndex !== i) {
                            console.log('Auto-updating file select from', fileSelect.value, 'to', data.file);
                            fileSelect.selectedIndex = i;
                        }
                        break;
                    }
                }
            } else if (fileSelectInteracting) {
                console.log('Skipping file select update - user is interacting');
            }
        }
    } catch (error) {
        console.error('Error refreshing playback status:', error);
    }
}

async function loadFile() {
    const select = document.getElementById('file-select');
    const file = select.value;

    try {
        console.log('Loading file:', file);
        const response = await fetch(`${API_BASE}/api/playback/load`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({file})
        });
        const data = await response.json();

        if (data.success) {
            console.log('File loaded successfully:', file);
            // Reset interaction flag immediately when Load is clicked
            fileSelectInteracting = false;
            // Wait a moment for Sushi to update, then refresh
            await new Promise(resolve => setTimeout(resolve, 100));
            await refreshPlaybackStatus();
        } else {
            alert('Error loading file: ' + data.error);
            fileSelectInteracting = false;
        }
    } catch (error) {
        console.error('Error loading file:', error);
        alert('Error loading file');
        fileSelectInteracting = false;
    }
}

async function playbackPlay() {
    try {
        const response = await fetch(`${API_BASE}/api/playback/play`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            await refreshPlaybackStatus();
        } else {
            alert('Error starting playback: ' + data.error);
        }
    } catch (error) {
        console.error('Error starting playback:', error);
        alert('Error starting playback');
    }
}

async function playbackStop() {
    try {
        const response = await fetch(`${API_BASE}/api/playback/stop`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            await refreshPlaybackStatus();
        } else {
            alert('Error stopping playback: ' + data.error);
        }
    } catch (error) {
        console.error('Error stopping playback:', error);
        alert('Error stopping playback');
    }
}

async function setPlaybackVolume(volume) {
    try {
        await fetch(`${API_BASE}/api/playback/volume`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({volume})
        });
    } catch (error) {
        console.error('Error setting playback volume:', error);
    }
}

// ============================================================================
// INPUT VOLUME FUNCTIONS
// ============================================================================

async function setInput1Volume(volume) {
    try {
        await fetch(`${API_BASE}/api/input1/volume`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({volume})
        });
    } catch (error) {
        console.error('Error setting input1 volume:', error);
    }
}

async function loadInput1Volume() {
    try {
        const response = await fetch(`${API_BASE}/api/input1/volume`);
        const data = await response.json();
        if (data.success) {
            const volume = data.volume;
            document.getElementById('input1-volume').value = volume;
            document.getElementById('input1-volume-value').textContent = volume.toFixed(1) + ' dB';
        }
    } catch (error) {
        console.error('Error loading input1 volume:', error);
    }
}

async function setInput2Volume(volume) {
    try {
        await fetch(`${API_BASE}/api/input2/volume`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({volume})
        });
    } catch (error) {
        console.error('Error setting input2 volume:', error);
    }
}

async function loadInput2Volume() {
    try {
        const response = await fetch(`${API_BASE}/api/input2/volume`);
        const data = await response.json();
        if (data.success) {
            const volume = data.volume;
            document.getElementById('input2-volume').value = volume;
            document.getElementById('input2-volume-value').textContent = volume.toFixed(1) + ' dB';
        }
    } catch (error) {
        console.error('Error loading input2 volume:', error);
    }
}

async function setMidiVolume(volume) {
    try {
        await fetch(`${API_BASE}/api/midi/volume`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({volume})
        });
    } catch (error) {
        console.error('Error setting MIDI volume:', error);
    }
}

async function loadMidiVolume() {
    try {
        const response = await fetch(`${API_BASE}/api/midi/volume`);
        const data = await response.json();
        if (data.success) {
            const volume = data.volume;
            document.getElementById('midi-volume').value = volume;
            document.getElementById('midi-volume-value').textContent = volume.toFixed(1) + ' dB';
        }
    } catch (error) {
        console.error('Error loading MIDI volume:', error);
    }
}

// ============================================================================
// EFFECTS FUNCTIONS
// ============================================================================

async function initEffects() {
    await loadEffectsMini('input1');
    await loadEffectsMini('input2');
}

// Toggle panel expand/collapse
function togglePanel(header) {
    const content = header.nextElementSibling;
    const arrow = header.querySelector('span:last-child');

    if (content.style.maxHeight && content.style.maxHeight !== '0px') {
        // Collapse
        content.style.maxHeight = '0px';
        content.style.opacity = '0';
        arrow.style.transform = 'rotate(-90deg)';
    } else {
        // Expand
        content.style.maxHeight = content.scrollHeight + 'px';
        content.style.opacity = '1';
        arrow.style.transform = 'rotate(0deg)';
    }
}

// Show effects modal
function showEffectsModal(track) {
    const modal = document.getElementById('effects-modal');
    const title = document.getElementById('modal-title');
    const content = document.getElementById('modal-effects-content');

    title.textContent = track === 'input1' ? 'Guitar/Mic - Effects Chain' : 'Tablet/Keys - Effects Chain';
    modal.classList.remove('hidden');

    // Load full effects into modal
    loadEffectsFull(track, content);
}

// Hide effects modal
function hideEffectsModal() {
    const modal = document.getElementById('effects-modal');
    modal.classList.add('hidden');
}

// Close modal on Escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        hideEffectsModal();
    }
});

// Load mini view of effects (just show active count)
async function loadEffectsMini(track) {
    try {
        const response = await fetch(`${API_BASE}/api/effects/${track}`);
        const data = await response.json();

        if (data.success) {
            const container = document.getElementById(`${track}-effects-mini`);
            const activeCount = data.effects.filter(e => !e.bypassed).length;
            const totalCount = data.effects.length;

            container.innerHTML = `
                <div style="text-align: center; padding: 20px 0;">
                    <div style="font-size: 2em; font-weight: bold; color: #00d4ff;">${activeCount}</div>
                    <div style="font-size: 0.9em; color: #888;">of ${totalCount} effects active</div>
                </div>
            `;
        }
    } catch (error) {
        console.error(`Error loading ${track} effects mini:`, error);
    }
}

// Load full effects view
async function loadEffectsFull(track, container) {
    try {
        const response = await fetch(`${API_BASE}/api/effects/${track}`);
        const data = await response.json();

        if (data.success) {
            renderEffectsFull(track, data.effects, container);
        }
    } catch (error) {
        console.error(`Error loading ${track} effects:`, error);
    }
}

function renderEffectsFull(track, effects, container) {
    container.innerHTML = '';

    if (effects.length === 0) {
        container.innerHTML = '<p>No effects found</p>';
        return;
    }

    effects.forEach(effect => {
        const card = document.createElement('div');
        card.className = 'effect-card' + (effect.bypassed ? '' : ' active');
        card.id = `${track}-${effect.name}`;

        let html = `
            <div class="effect-header">
                <div class="effect-name">${effect.label}</div>
                <label class="toggle-switch">
                    <input type="checkbox" ${effect.bypassed ? '' : 'checked'}
                           onchange="toggleEffectAndRefresh('${track}', '${effect.name}', this.checked)">
                    <span class="toggle-slider"></span>
                </label>
            </div>
        `;

        // Add parameter controls
        if (effect.parameters.length > 0) {
            html += '<div class="effect-params">';
            effect.parameters.forEach(param => {
                html += `
                    <div class="slider-container">
                        <div class="slider-label">
                            <span>${param.label}</span>
                            <span id="${track}-${effect.name}-${param.name}-value">${formatParamValue(param)}</span>
                        </div>
                        <input type="range"
                               id="${track}-${effect.name}-${param.name}"
                               min="${param.min}"
                               max="${param.max}"
                               step="${getStep(param)}"
                               value="${param.value}"
                               oninput="setEffectParameter('${track}', '${effect.name}', '${param.name}', this.value, '${param.unit}')">
                    </div>
                `;
            });
            html += '</div>';
        }

        card.innerHTML = html;
        container.appendChild(card);
    });
}

// Toggle effect and refresh mini view
async function toggleEffectAndRefresh(track, processor, enabled) {
    await toggleEffect(track, processor, enabled);
    await loadEffectsMini(track);
}

function formatParamValue(param) {
    let value = param.value.toFixed(2);
    if (param.unit) {
        value += ' ' + param.unit;
    }
    return value;
}

function getStep(param) {
    const range = param.max - param.min;
    if (range <= 1) return 0.01;
    if (range <= 10) return 0.1;
    return 1;
}

async function toggleEffect(track, processor, enabled) {
    try {
        const response = await fetch(`${API_BASE}/api/effects/${track}/${processor}/bypass`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({bypassed: !enabled})
        });
        const data = await response.json();

        if (data.success) {
            // Update card styling
            const card = document.getElementById(`${track}-${processor}`);
            if (enabled) {
                card.classList.add('active');
            } else {
                card.classList.remove('active');
            }
        } else {
            alert('Error toggling effect: ' + data.error);
        }
    } catch (error) {
        console.error('Error toggling effect:', error);
        alert('Error toggling effect');
    }
}

async function setEffectParameter(track, processor, parameter, value, unit) {
    // Update display immediately
    const displayEl = document.getElementById(`${track}-${processor}-${parameter}-value`);
    if (displayEl) {
        let displayValue = parseFloat(value).toFixed(2);
        if (unit) displayValue += ' ' + unit;
        displayEl.textContent = displayValue;
    }

    // Send to server
    try {
        await fetch(`${API_BASE}/api/effects/${track}/${processor}/parameter`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({parameter, value: parseFloat(value)})
        });
    } catch (error) {
        console.error('Error setting parameter:', error);
    }
}

// ============================================================================
// MIDI FUNCTIONS
// ============================================================================

async function initMidi() {
    await refreshMidiStatus();
    await loadInstruments();
    await loadPrograms();
}

async function refreshMidiStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/midi/status`);
        const data = await response.json();

        const statusEl = document.getElementById('midi-status');

        if (data.success && data.connected) {
            statusEl.textContent = 'Connected';
            statusEl.className = 'status playing';
        } else if (data.success && data.keyboard_port) {
            statusEl.textContent = 'Disconnected';
            statusEl.className = 'status stopped';
        } else {
            statusEl.textContent = 'No Keyboard';
            statusEl.className = 'status stopped';
        }
    } catch (error) {
        console.error('Error refreshing MIDI status:', error);
        const statusEl = document.getElementById('midi-status');
        statusEl.textContent = 'Error';
        statusEl.className = 'status stopped';
    }
}

async function loadInstruments() {
    try {
        const response = await fetch(`${API_BASE}/api/midi/instruments`);
        const data = await response.json();

        if (data.success) {
            const select = document.getElementById('instrument-select');
            select.innerHTML = '';

            // Add all available instruments
            data.instruments.forEach(instrument => {
                const option = document.createElement('option');
                option.value = instrument.processor;
                option.textContent = instrument.name;
                if (instrument.processor === data.current) {
                    option.selected = true;
                }
                select.appendChild(option);
            });

            console.log(`Loaded ${data.instruments.length} instruments, current: ${data.current}`);
        }
    } catch (error) {
        console.error('Error loading instruments:', error);
    }
}

async function switchInstrument() {
    try {
        const select = document.getElementById('instrument-select');
        const processor = select.value;

        console.log('Switching to instrument:', processor);

        const response = await fetch(`${API_BASE}/api/midi/instruments/switch`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({processor})
        });
        const data = await response.json();

        if (data.success) {
            console.log('Instrument switched successfully to:', data.active_instrument);
            // Reload programs for the new instrument
            await loadPrograms();
        } else {
            alert('Error switching instrument: ' + data.error);
            await loadInstruments(); // Reload instruments to revert dropdown
        }
    } catch (error) {
        console.error('Error switching instrument:', error);
        alert('Error switching instrument');
        await loadInstruments(); // Reload instruments to revert dropdown
    }
}

async function loadPrograms() {
    try {
        const response = await fetch(`${API_BASE}/api/midi/programs`);
        const data = await response.json();

        if (data.success) {
            const select = document.getElementById('program-select');
            select.innerHTML = '';

            // Add all available programs
            data.programs.forEach(program => {
                const option = document.createElement('option');
                option.value = program.id;
                option.textContent = program.name;
                if (program.id === data.current_program) {
                    option.selected = true;
                }
                select.appendChild(option);
            });

            console.log(`Loaded ${data.programs.length} programs for ${data.current_instrument}, current: ${data.current_program}`);
        }
    } catch (error) {
        console.error('Error loading programs:', error);
    }
}

async function switchProgram() {
    try {
        const select = document.getElementById('program-select');
        const programId = parseInt(select.value);

        console.log('Switching to program:', programId);

        const response = await fetch(`${API_BASE}/api/midi/programs/switch`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({program_id: programId})
        });
        const data = await response.json();

        if (data.success) {
            console.log(`Program switched to: ${data.program_name} on ${data.instrument}`);
        } else {
            alert('Error switching program: ' + data.error);
            await loadPrograms(); // Reload programs to revert dropdown
        }
    } catch (error) {
        console.error('Error switching program:', error);
        alert('Error switching program');
        await loadPrograms(); // Reload programs to revert dropdown
    }
}

async function reconnectMidi() {
    try {
        const statusEl = document.getElementById('midi-status');
        statusEl.textContent = 'Connecting...';
        statusEl.className = 'status stopped';

        const response = await fetch(`${API_BASE}/api/midi/reconnect`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            await refreshMidiStatus();
            alert(`MIDI keyboard reconnected successfully\n${data.keyboard_port} → ${data.sushi_port}`);
        } else {
            await refreshMidiStatus();
            alert('Error reconnecting MIDI: ' + data.error);
        }
    } catch (error) {
        console.error('Error reconnecting MIDI:', error);
        await refreshMidiStatus();
        alert('Error reconnecting MIDI: ' + error);
    }
}

// ============================================================================
// RECORDING FUNCTIONS
// ============================================================================

async function startRecording() {
    try {
        const response = await fetch(`${API_BASE}/api/recording/start`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            await refreshRecordingStatus();
        } else {
            alert('Error starting recording: ' + data.error);
        }
    } catch (error) {
        console.error('Error starting recording:', error);
        alert('Error starting recording');
    }
}

async function stopRecording() {
    try {
        const response = await fetch(`${API_BASE}/api/recording/stop`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            // Wait a moment for file to be finalized
            await new Promise(resolve => setTimeout(resolve, 1000));
            await refreshRecordingStatus();
        } else {
            alert('Error stopping recording: ' + data.error);
        }
    } catch (error) {
        console.error('Error stopping recording:', error);
        alert('Error stopping recording');
    }
}

async function refreshRecordingStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/recording/status`);
        const data = await response.json();

        if (data.success) {
            const statusEl = document.getElementById('recording-status');
            const downloadBtn = document.getElementById('download-recording-btn');

            if (data.available === false) {
                statusEl.textContent = 'Not Available';
                statusEl.className = 'status stopped';
            } else if (data.recording) {
                statusEl.textContent = 'Recording';
                statusEl.className = 'status recording';
                // Disable download while recording
                downloadBtn.disabled = true;
                downloadBtn.style.opacity = '0.5';
            } else {
                statusEl.textContent = 'Ready';
                statusEl.className = 'status stopped';
                downloadBtn.style.opacity = '1';
            }
        }

        // Also refresh recording info
        await refreshRecordingInfo();
    } catch (error) {
        console.error('Error refreshing recording status:', error);
    }
}

async function refreshRecordingInfo() {
    try {
        const statusResponse = await fetch(`${API_BASE}/api/recording/status`);
        const statusData = await statusResponse.json();

        // Don't show info while recording
        if (statusData.success && statusData.recording) {
            const infoEl = document.getElementById('recording-info');
            infoEl.innerHTML = '<span style="color: #ff006e;">Recording in progress...<br>Stop recording to download</span>';
            return;
        }

        const response = await fetch(`${API_BASE}/api/recording/info`);
        const data = await response.json();

        const infoEl = document.getElementById('recording-info');
        const downloadBtn = document.getElementById('download-recording-btn');

        if (data.success && data.exists) {
            infoEl.innerHTML = `Last: ${data.size_formatted}<br>${data.modified}`;
            downloadBtn.disabled = false;
        } else {
            infoEl.textContent = 'No recording';
            downloadBtn.disabled = true;
        }
    } catch (error) {
        console.error('Error refreshing recording info:', error);
    }
}

async function downloadRecording() {
    try {
        // Check if currently recording
        const statusResponse = await fetch(`${API_BASE}/api/recording/status`);
        const statusData = await statusResponse.json();

        if (statusData.success && statusData.recording) {
            alert('Please stop recording before downloading.\n\nClick the "Stop" button first, then download.');
            return;
        }

        // Open download in new window
        window.open(`${API_BASE}/api/recording/download`, '_blank');
    } catch (error) {
        console.error('Error downloading recording:', error);
        alert('Error downloading recording');
    }
}

// ============================================================================
// MASTER FUNCTIONS
// ============================================================================

async function initMaster() {
    try {
        const response = await fetch(`${API_BASE}/api/master/volume`);
        const data = await response.json();

        if (data.success) {
            const slider = document.getElementById('master-volume-slider');
            slider.value = data.volume;
            document.getElementById('master-volume-value').textContent = Math.round(data.volume * 100) + '%';
        }
    } catch (error) {
        console.error('Error initializing master volume:', error);
    }
}

async function setMasterVolume(volume) {
    try {
        await fetch(`${API_BASE}/api/master/volume`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({volume})
        });
    } catch (error) {
        console.error('Error setting master volume:', error);
    }
}

// ============================================================================
// STATUS REFRESH
// ============================================================================

async function refreshStatus() {
    await refreshPlaybackStatus();
    await refreshRecordingStatus();
    await refreshMidiStatus();
    // Refresh mini views
    await loadEffectsMini('input1');
    await loadEffectsMini('input2');
}
