# PiCar-X — AI Robot Smart Car (Raspberry Pi)

An AI-powered robot car built on the **SunFounder PiCar-X** kit, running on a Raspberry Pi. It combines computer vision, voice interaction, and classic robotics (line following, obstacle avoidance, object following) with support for multiple LLMs (ChatGPT, Gemini, Grok, DeepSeek, Qwen, local Ollama models, and more).

![Status](https://img.shields.io/badge/status-active-brightgreen) ![Platform](https://img.shields.io/badge/platform-Raspberry%20Pi-red) ![Language](https://img.shields.io/badge/language-Python-blue)

---

## Overview

PiCar-X is an aluminium-alloy chassis robot car controlled by a Raspberry Pi via a Robot HAT expansion board. It uses ultrasonic and grayscale sensors for autonomous navigation, a 5MP camera for vision tasks (face, color, gesture, and road sign recognition), and steering/camera servos for movement and pan-tilt control.

This repo contains the embedded software running on the Pi: drive logic, sensor handling, vision pipelines, voice I/O, and (optionally) LLM-based interaction.

---

## Hardware Specifications

| Component | Detail |
|---|---|
| Compatible boards | Raspberry Pi 5 / 4 / 3B+ / 3B / Zero 2W (**not included**) |
| Camera | 5 MP |
| Sensors | Ultrasonic, Grayscale (line tracking) |
| Servos | 3 x 9g servo (2x steering/camera pan-tilt, 1x camera tilt) |
| Motors | 2x DC motor (rear drive) |
| Expansion board | Robot HAT |
| Chassis | Aluminium alloy |
| Charging time | ~2–3 hours |
| Control app | SunFounder Controller / Ezblock |

## Software Features

- **Driving modes**: Line Following, Obstacle Avoidance, Object Following
- **Vision recognition**: Face recognition, color recognition, gesture recognition, road sign recognition (OpenCV / MediaPipe)
- **Voice interaction**: Text-to-Speech (TTS) and Speech-to-Text (STT)
- **AI/LLM integration**: ChatGPT, Gemini, Grok, DeepSeek, Qwen, Doubao, and local models via Ollama
- **Programming languages**: Python (primary), Scratch (via Ezblock, for beginners)

---

## Prerequisites

- Raspberry Pi (4/5 recommended for vision and LLM workloads) with Raspberry Pi OS installed
- PiCar-X kit fully assembled (see SunFounder's assembly guide)
- Internet/Wi-Fi connection (for cloud LLMs and initial setup)
- Python 3.9+
- (Optional) API key(s) for any cloud LLM you plan to use

---

## Installation

```bash
# Clone this repository onto the Raspberry Pi
git clone <your-repo-url> picar-x-project
cd picar-x-project

# Run SunFounder's install script for Robot HAT + PiCar-X libraries
git clone https://github.com/sunfounder/picar-x.git
cd picar-x
sudo python3 install.py

# Install Python dependencies for this project
pip3 install -r requirements.txt
```

> Reboot the Pi after installation so the Robot HAT services and I2C/SPI interfaces initialize correctly.

---

## Configuration

1. Copy the example environment file and fill in your details:
   ```bash
   cp .env.example .env
   ```
2. Set Wi-Fi/network details if using headless setup.
3. Add API keys for any LLM provider(s) you want to enable:
   ```env
   OPENAI_API_KEY=
   GEMINI_API_KEY=
   GROK_API_KEY=
   OLLAMA_HOST=http://localhost:11434   # for local models
   ```
4. Calibrate servos and motors on first run (see `calibration.py`).

---

## Usage

```bash
# Start the main control loop
python3 main.py

# Run a specific mode directly
python3 modes/line_following.py
python3 modes/obstacle_avoidance.py
python3 modes/object_following.py

# Launch voice + AI assistant mode
python3 assistant.py
```

Remote control is also available through the **SunFounder Controller** app or **Ezblock** (for block-based/Scratch programming).

---

## Project Structure

```
picar-x-project/
├── main.py                # Entry point / mode selector
├── assistant.py            # Voice + LLM interaction loop
├── calibration.py          # Servo/motor calibration utility
├── modes/
│   ├── line_following.py
│   ├── obstacle_avoidance.py
│   └── object_following.py
├── vision/
│   ├── face_recognition.py
│   ├── color_recognition.py
│   ├── gesture_recognition.py
│   └── road_sign_recognition.py
├── sensors/
│   ├── ultrasonic.py
│   └── grayscale.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## Troubleshooting

| Issue | Fix |
|---|---|
| No motor/servo response | Re-run `install.py`, check Robot HAT is seated correctly, recalibrate |
| Camera not detected | Enable camera interface via `sudo raspi-config` |
| Wi-Fi/voice features fail | Confirm internet connection and API keys in `.env` |
| Jerky line following | Recalibrate grayscale sensor thresholds for your floor surface |

---

## Resources

- Official curriculum: [picar-x-v20.rtfd.io](https://picar-x-v20.rtfd.io) (includes 15 video courses)
- SunFounder PiCar-X GitHub: https://github.com/sunfounder/picar-x
- SunFounder forum: https://forum.sunfounder.com

---

## License

Specify your project's license here (e.g., MIT).
