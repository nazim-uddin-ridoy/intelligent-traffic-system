# Bangladesh Intelligent Traffic Violation Detection & Automated E-Challan System

An end-to-end, modular, and automated Computer Vision & E-Governance platform designed for **Dhaka Metropolitan Police (DMP)** and the **Bangladesh Road Transport Authority (BRTA)** under the **Road Transport Act, 2018 (সড়ক পরিবহন আইন, ২০১৮)**.

The system features real-time CCTV monitoring, Automatic Number Plate Recognition (ANPR) for Bangladeshi vehicle plates, rider facial recognition, BRTA central database lookup, automatic tamper-evident PDF e-challan generation in **BDT (৳)**, a **Citizen Mobile Payment Portal (bKash / Nagad / Rocket / Upay)**, and a dedicated **AI Video Upload Detector** to analyze any traffic video file.

---

## 🇧🇩 Key Bangladesh Features & Legal Framework

1. **Road Transport Act, 2018 (সড়ক পরিবহন আইন, ২০১৮) Compliance**:
   - **Signal Jumping (লাল বাতি অমান্য)**: Section 87 / 89 — Fine: **৳১,০০০ (BDT 1,000)**
   - **Riding Without Helmet (হেলমেট ছাড়া চালনা)**: Section 92(1) — Fine: **৳১,০০০ (BDT 1,000)**
   - **Triple Riding / Pillion Overload (অতিরিক্ত আরোহী)**: Section 88 — Fine: **৳২,০০০ (BDT 2,000)**
   - **Over Speeding (গতিসীমা লঙ্ঘন)**: Section 86 — Fine: **৳২,০০০ (BDT 2,000)**
2. **Bangladesh ANPR Engine**:
   - Localized for BRTA vehicle plate formats across **Dhaka Metro (ঢাকা মেট্রো)**, **Chattogram Metro (চট্টগ্রাম মেট্রো)**, and **Sylhet Metro (সিলেট মেট্রো)**:
     - `DHAKA METRO-GA 13-4567` (Private Car)
     - `DHAKA METRO-HA 12-3456` (Motorcycle)
     - `DHAKA METRO-LA 45-8912` (Motorcycle)
     - `CHATTA METRO-CHA 11-2233` (Microbus)
     - `DHAKA METRO-BA 14-1234` (Bus)
     - `DHAKA METRO-THA 11-5544` (CNG Auto-rickshaw)
3. **📹 AI Video Upload Detector ("AI Detector")**:
   - Upload any traffic video (`.mp4`, `.avi`, `.mov`, `.mkv`) from CCTV or Dashcam.
   - The AI engine processes frames, tracks vehicle trajectories, identifies traffic infractions at exact second timestamps, extracts license plates, crops driver/rider faces, queries BRTA, and automatically issues E-Challans.
   - Outputs an annotated video with visual bounding boxes, tracking labels, and violation banners alongside a chronological infraction timeline.
   - Includes **1-Click Sample Dhaka Video Analysis** for instant testing.
4. **Automated BRTA E-Challan Generation (PDF in BDT ৳)**:
   - Official Bangladesh Government & DMP header.
   - Embedded QR code for instant MFS verification and payment.
   - 3-part photographic proof: Annotated Scene snapshot, Zoomed License Plate, and Rider/Driver face.
   - Legal notice, compounding terms, and DMP Deputy Commissioner digital sign-off.
5. **DMP Traffic Command Center (Live CCTV)**:
   - Live stream of Shahbagh Intersection (Cam-04) at 25 FPS with detection overlays.
   - Interactive traffic light control (RED / YELLOW / GREEN / AUTO-CYCLE).
   - Real-time infraction stream and tamper-evident anti-corruption audit trail.
6. **Citizen Mobile Payment Portal (MFS Integration)**:
   - Search by BRTA Registration Number or DMP Challan ID.
   - Direct online fine payment using **bKash (বিকাশ)**, **Nagad (নগদ)**, **Rocket (রকেট)**, and **Upay**.
   - Instant receipt generation with MFS transaction reference.
7. **BRTA Central Database Integration**:
   - Verification of vehicle make/model, owner contact, address, chassis number, engine number, tax token validity, and fitness certificate.

---

## 📐 Workflow Architecture

```
   CCTV Stream (DMP Cam-04) OR User-Uploaded Traffic Video (.mp4)
                                  ↓
                  AI Frame Extraction & MOT Tracking
                                  ↓
      Violation Detection Engine (Road Transport Act, 2018):
      ├── Section 87: Signal Jumping (Stop Line)
      ├── Section 92(1): Helmet Absence
      ├── Section 88: Triple Riding
      └── Section 86: Speed Trap (S1 - S2)
                                  ↓
        Bangladesh ANPR (BRTA Metro Plates) & Face Extraction
                                  ↓
        BRTA Central Registry Lookup (Owner, Tax Token, Fitness)
                                  ↓
        Automated DMP E-Challan Generation (PDF in BDT ৳ + QR Code)
                                  ↓
 ┌────────────────────────────────┼────────────────────────────────┐
 ▼                                ▼                                ▼
DMP Live Command Center    AI Video Detector Timeline    Citizen MFS Payment Portal
 (Live CCTV, Audit Trail)  (Annotated Playback + Crops)  (bKash / Nagad Checkout)
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- Installed dependencies:
```bash
pip install opencv-python fastapi uvicorn pillow reportlab python-multipart
```

### 2. Launch the System
From the project root:
```bash
python run.py
```
Open your browser:
- **Web Application**: `http://localhost:8000`
- **Interactive API Docs (Swagger)**: `http://localhost:8000/docs`

---

## 🧪 How to Test All Features

### 1. Test AI Video Detector (Video Upload Feature):
1. In the top navigation bar, click **📹 AI Video Detector**.
2. Either drag & drop any traffic video file (`.mp4`, `.avi`, `.mov`) into the upload dropzone, or click **⚡ Analyze Sample Dhaka Video (1-Click)**.
3. Watch the AI frame-by-frame progress bar (0% -> 100%).
4. The system reveals the **AI Annotated Video Player** showing vehicles with bounding boxes and violation tags, alongside the **Detected Infractions Timeline**.
5. Click on any infraction card in the timeline to inspect the photographic evidence (Scene snapshot, Bangladesh plate crop, rider face crop) and click **📄 PDF Challan** to download the official notice.

### 2. Test Live Command Center & Signal Control:
1. In the top bar, click **🖥️ Live Command Center**.
2. Click **🔴 RED** on the DMP Traffic Signal Controller.
3. Under "Trigger Bangladesh Test Scenario", click:
   - **⚡ Signal Jump (৳1,000)** -> Car crosses stop line during red signal.
   - **🪖 No Helmet (৳1,000)** -> Motorcyclist without helmet flagged under Sec 92(1).
   - **🏍️ Triple Riding (৳2,000)** -> Motorcycle with 3 riders flagged under Sec 88.
   - **🏎️ Speed Trap (৳2,000)** -> Vehicle driving 82.5 km/h over 50 km/h urban limit flagged under Sec 86.
4. Observe the live alert ticker flash and official PDF e-challans generated instantly.

### 3. Test Citizen MFS Payment (bKash / Nagad):
1. In the top bar, click **📱 Citizen E-Pay (bKash/Nagad)**.
2. Search for plate `DHAKA METRO-GA 13-4567` or click any quick chip.
3. Review the pending challan details and violation evidence snapshot.
4. Click **Pay Fine (bKash)** -> Select **bKash (বিকাশ)** -> Click **Confirm & Pay via MFS**.
5. The challan status instantly flips to **PAID** with a unique transaction reference (e.g. `BKASH-TXN-...`), and the stamped payment clearance receipt PDF is ready for download.

### 4. Query BRTA National Registry:
1. Under the Command Center tabs, click **🔍 BRTA National Vehicle Database**.
2. Search `DHAKA METRO-GA 13-4567` to view owner name, registered address, chassis number, engine number, tax token, and fitness validity.

---

## 📁 Project Structure

```
intelligent-traffic-system/
├── backend/
│   └── main.py                     # FastAPI server, REST routes, video upload, streaming
├── core/
│   ├── detector.py                 # Multi-class vehicle detector, MOT tracker, face locator
│   ├── violation_engine.py         # Road Transport Act 2018 rules (Signal, Helmet, Triple, Speed)
│   ├── anpr_engine.py              # Bangladesh BRTA license plate extractor & OCR
│   └── video_processor.py          # DMP CCTV HUD overlay and live 25 FPS stream
├── database/
│   ├── models.py                   # BRTA vehicle, violation, and challan dataclasses
│   └── db_service.py               # SQLite repository with Bangladesh vehicles and audit logger
├── services/
│   ├── brta_service.py             # BRTA central vehicle and driving license registry service
│   ├── challan_generator.py        # Official DMP/BRTA PDF E-Challan generator (BDT ৳)
│   └── video_detector_service.py   # AI Video Detector pipeline for uploaded video files
├── frontend/
│   ├── index.html                  # Command Center, AI Video Detector, and Citizen MFS UI
│   ├── styles.css                  # Dark theme styling, video player, and MFS branding
│   └── app.js                      # Upload handler, timeline rendering, and bKash checkout
├── scripts/
│   ├── generate_assets.py          # Demo assets and initial Bangladesh challans
│   └── generate_dhaka_video.py     # Bundled realistic Dhaka traffic video generator
├── tests/
│   ├── test_system.py              # Core vision & Road Transport Act 2018 tests
│   ├── test_api.py                 # REST API and MFS payment tests
│   └── test_video_detector.py      # AI Video Detector pipeline tests
├── data/
│   ├── sample_videos/              # Bundled Dhaka traffic test videos
│   ├── uploads/                    # User uploaded traffic videos
│   ├── processed_videos/           # AI annotated output videos
│   ├── evidence/                   # Scene snapshots, plate crops, face crops
│   ├── challans/                   # Official BRTA PDF e-challans
│   └── traffic_system.db           # SQLite database
├── run.py                          # Startup script
└── README.md                       # Documentation
```
