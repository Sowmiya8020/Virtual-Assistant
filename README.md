# Virtual-Assistant
This project assists visually impaired individuals through hands-free voice interaction. It enables users to send WhatsApp and email messages without typing, supports multilingual translation, and uses YOLO for real-time object detection. With NLP, it performs daily tasks intelligently, improving accessibility and independence.

Key Features
1. WhatsApp Messaging (API-Based)
Send WhatsApp messages using simple voice commands
Contact details auto-fetched from database
Fully hands-free communication

2. Email Messaging (SMTP - TCP/IP)
Voice-based email drafting and sending
Uses SMTP protocol for secure delivery
Eliminates manual typing completely

3. Contact Database
Stores:
Contact Name
Phone Number
Email Address
Assistant automatically fetches contact details when user gives a command.
   
4. Full Voice Interaction
Speech-to-Text (STT)
Text-to-Speech (TTS)
Enables complete screen-free usage
Designed especially for visually impaired users

5. NLP (Natural Language Processing)
Understands intent from voice commands
Supports multiple actions
Provides clear spoken responses

6. Object Detection (YOLO / YOLOv5 / YOLOv8)
Uses camera to identify surrounding objects
Announces detected objects through audio
Helps visually impaired users navigate safely

7. Multilingual Translation
Voice-based language translation
Supports multiple languages
Helps users communicate easily

| Component            | Technology Used                |
| -------------------- | ------------------------------ |
| Programming Language | Python                         |
| Speech Input         | SpeechRecognition / Google STT |
| Speech Output        | pyttsx3 / gTTS                 |
| Messaging            | WhatsApp API                   |
| Email                | SMTP (TCP/IP)                  |
| Object Detection     | YOLO                           |
| NLP                  | spaCy / transformers           |
| Database             | SQLite / MySQL                 |
| Backend (optional)   | Flask                          |
| Other                | OpenCV, threading              |


Folder Structure:

Virtual-Assistant/
│
├── main.py
├── requirements.txt
├── README.md
│
├── modules/
│   ├── voice_input.py
│   ├── voice_output.py
│   ├── whatsapp.py
│   ├── email_sender.py
│   ├── translator.py
│   ├── nlp_processor.py
│   ├── object_detection.py
│   └── database.py
│
├── models/
│   └── yolov8n.pt
│
├── database/
│   └── contacts.db
│
└── assets/
    ├── sample_images/
    └── audio_files/
