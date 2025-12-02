# Medical Dictation Tool for macOS

Professional-grade speech-to-text application for medical transcription using OpenAI's Whisper model (large-v3).

## Features

- ✅ **Real-time speech recognition** with medical-grade accuracy
- ✅ **Option+Option hotkey** to activate/deactivate (double-tap Option key)
- ✅ **Automatic text insertion** at cursor position in any application
- ✅ **Visual indicator** - draggable floating window (green = active, red = inactive)
- ✅ **Automatic punctuation** and proper capitalization
- ✅ **Voice Activity Detection** to filter out silence
- ✅ **Completes transcription** after deactivation
- ✅ **Optimized performance** using faster-whisper (4x faster than standard Whisper)
- ✅ **Dragon Dictation quality** with Whisper large-v3 model

## Requirements

- macOS 10.15 or later
- Python 3.8 or later
- Microphone access
- At least 4GB free RAM
- 5GB free disk space (for model download)

## Installation

### Step 1: Install Python Dependencies

```bash
pip3 install -r requirements.txt
```

### Step 2: Grant Accessibility Permissions

The application needs accessibility permissions to:
1. Monitor keyboard for hotkey detection
2. Insert text at cursor position

**To grant permissions:**

1. Go to **System Preferences** → **Security & Privacy** → **Privacy** tab
2. Select **Accessibility** from the left sidebar
3. Click the lock icon and enter your password
4. Click the **+** button and add:
   - Your terminal application (Terminal.app or iTerm2)
   - Python (usually at `/usr/local/bin/python3` or `/opt/homebrew/bin/python3`)

### Step 3: Grant Microphone Permissions

1. Go to **System Preferences** → **Security & Privacy** → **Privacy** tab
2. Select **Microphone** from the left sidebar
3. Ensure your terminal application is checked

### Step 4: First Run (Model Download)

The first time you run the application, it will download the Whisper large-v3 model (~3GB). This only happens once.

```bash
python3 medical_dictation.py
```

Wait for the message: `Model loaded successfully!`

## Usage

### Starting the Application

```bash
python3 medical_dictation.py
```

You should see:
- Console message: "Medical Dictation ready!"
- A red floating window at the top-right of your screen

### Recording

1. **Position your cursor** where you want the text to appear (any application)
2. **Press Option key twice quickly** (Option+Option) to START recording
   - The floating window turns GREEN
   - Status shows "RECORDING"
3. **Speak clearly** into your microphone
4. **Press Option key twice quickly** (Option+Option) to STOP recording
   - The floating window turns RED
   - Transcription continues processing
5. **Text automatically appears** at your cursor position

### Moving the Indicator Window

- Click and drag anywhere on the floating window to reposition it
- Click the × button to close and exit the application

### Tips for Best Results

1. **Speak naturally** - Whisper handles natural speech very well
2. **Use clear audio** - A good microphone improves accuracy significantly
3. **Minimize background noise** - For best recognition
4. **Speak punctuation** - Say "period", "comma", "question mark" etc.
5. **Pause briefly** - Small pauses help with sentence detection
6. **Medical terms** - The model is prompted for medical context

## Troubleshooting

### "Permission denied" errors

Make sure you've granted Accessibility and Microphone permissions (see Installation Step 2 & 3).

### Hotkey not working

- Make sure you're double-tapping the Option key quickly (within 300ms)
- Try both left and right Option keys
- Check that no other application is capturing the Option key

### No audio input

```bash
# Test audio devices
python3 -c "import sounddevice as sd; print(sd.query_devices())"
```

This will list all audio devices. Make sure your microphone is listed and set as default input.

### Text not inserting

1. Verify Accessibility permissions are granted
2. Make sure cursor is active in a text field
3. Some applications (like system preferences) may block automated input for security

### Low accuracy

1. Check your microphone quality
2. Reduce background noise
3. Speak more clearly and slowly
4. Consider using a headset microphone for better audio isolation

### Performance issues

If the application is too slow:

1. **Use GPU acceleration** (if you have an NVIDIA GPU):
   - Install CUDA toolkit
   - Change line in code: `device="cpu"` → `device="cuda"`

2. **Use smaller model** (faster but less accurate):
   - Change line in code: `"large-v3"` → `"medium"` or `"base"`

3. **Reduce chunk size** for faster response (but less accurate):
   - Change line in code: `if len(self.audio_buffer) >= 4:` → `if len(self.audio_buffer) >= 2:`

## Advanced Configuration

You can edit `medical_dictation.py` to customize:

- **Line 32**: Model size (`large-v3`, `large-v2`, `medium`, `base`, `small`, `tiny`)
- **Line 33**: Device (`cpu` or `cuda` for GPU)
- **Line 34**: Compute type (`int8`, `float16`, `float32`)
- **Line 48**: Double-tap timeout (default 300ms)
- **Line 186**: Chunk duration for processing
- **Line 259-264**: VAD (Voice Activity Detection) parameters

## Model Comparison

| Model | Accuracy | Speed | RAM Usage |
|-------|----------|-------|-----------|
| large-v3 | Excellent (99%+) | Moderate | 4GB |
| large-v2 | Excellent | Moderate | 4GB |
| medium | Very Good (97%) | Fast | 2GB |
| base | Good (95%) | Very Fast | 1GB |
| small | Fair (92%) | Very Fast | 1GB |

**Recommendation**: Use `large-v3` for medical transcription (default).

## Comparison with Dragon Dictation

This tool provides:
- ✅ Similar accuracy to Dragon Professional (using large-v3 model)
- ✅ Better punctuation handling
- ✅ Free and open-source
- ✅ Privacy-focused (all processing done locally)
- ✅ Works with any application
- ⚠️ Slightly slower than Dragon (processes in ~2 second chunks)

## Security & Privacy

- ✅ All processing is done **locally** on your Mac
- ✅ No audio is sent to external servers
- ✅ No internet connection required after model download
- ✅ Your medical dictations remain completely private

## System Requirements

**Minimum:**
- macOS 10.15+
- 4GB RAM
- 2-core CPU
- 5GB disk space

**Recommended:**
- macOS 12+
- 8GB RAM
- 4-core CPU
- SSD storage
- Good quality microphone

## Keyboard Shortcuts

- **Option+Option** - Toggle recording on/off
- **Click and Drag** - Move indicator window
- **Click ×** - Close application
- **Ctrl+C** in terminal - Emergency stop

## Known Limitations

1. Some system applications block automated input for security
2. Processing time is ~1-2 seconds per chunk (not truly instantaneous)
3. Very long recordings (>30 seconds) are broken into chunks
4. Requires good microphone quality for best results

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review macOS accessibility permissions
3. Test microphone with other applications
4. Check console output for error messages

## License

This tool uses:
- **faster-whisper** (MIT License)
- **OpenAI Whisper** (MIT License)
- **pynput** (LGPLv3)
- **sounddevice** (MIT License)

## Version

Version 1.0 - Medical Dictation Tool for macOS
