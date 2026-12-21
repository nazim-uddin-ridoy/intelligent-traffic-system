"""
Generates authentic Bangladesh BRTA Smart Card Driving Licenses (Front & Back) in high-resolution PNG format.
Replicates the photographic standard of media_1793225731795.png using Edge/Chrome headless rendering.
"""
import os
import subprocess
import base64
import cv2

LICENSES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "assets", "licenses")
os.makedirs(LICENSES_DIR, exist_ok=True)

# Find Edge or Chrome executable
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not os.path.exists(EDGE_PATH):
    EDGE_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def file_to_b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

B64_BRTA = file_to_b64(os.path.join(LICENSES_DIR, "brta_emblem.png"))
B64_CREST = file_to_b64(os.path.join(LICENSES_DIR, "bd_govt_crest.png"))
B64_HOLO = file_to_b64(os.path.join(LICENSES_DIR, "holo_monument_triangle.png"))
B64_WM = file_to_b64(os.path.join(LICENSES_DIR, "brta_watermark.png"))

DRIVERS = [
    {
        "dl_no": "DK0123456L",
        "dl_display": "DK0123456L00001",
        "name_en": "MOHAMMAD RAFIQUL ISLAM",
        "name_bn": "মোহাম্মদ রফিকুল ইসলাম",
        "father": "LATE ABDUL MANNAN ISLAM",
        "dob": "14 JUN 1985",
        "blood": "B+",
        "issue": "10 APR 2018",
        "expiry": "09 APR 2028",
        "type_bn": "অপেশাদার মোটর ড্রাইভিং লাইসেন্স",
        "type_en": "Non-professional Motor Driving Licence",
        "authority": "BRTA, DHAKA",
        "nid": "19852691234500012",
        "address": "House 42, Road 11, Dhanmondi, Dhaka-1209",
        "emergency_phone": "+880 1711-234567",
        "photo_file": "driver_dk0123456l.jpg",
        "mrz_1": "IDBGD0123456L4<<<<<<<<<<<<<<<",
        "mrz_2": "8506145M2804098BGD<<<<<<<<<<<4",
        "mrz_3": "ISLAM<<MOHAMMAD<RAFIQUL<<<<<<<",
        "categories": [
            ("CLASS 1", "MOTORCYCLE", "Two-Wheeled Motor Vehicles (With/Without Gear)", "10-04-2018", "09-04-2028"),
            ("CLASS 2", "LIGHT", "Motor Car, Jeep, Microbus (GVW < 2,500 kg)", "10-04-2018", "09-04-2028"),
        ]
    },
    {
        "dl_no": "DK0882194M",
        "dl_display": "DK0882194M00003",
        "name_en": "TANVIR AHMED SHAKIB",
        "name_bn": "তানভীর আহমেদ সাকিব",
        "father": "MD. SHAKIL AHMED",
        "dob": "20 JUL 1996",
        "blood": "O+",
        "issue": "15 AUG 2021",
        "expiry": "14 AUG 2031",
        "type_bn": "অপেশাদার মোটর ড্রাইভিং লাইসেন্স",
        "type_en": "Non-professional Motor Driving Licence",
        "authority": "BRTA, DHAKA",
        "nid": "19962698765400034",
        "address": "Flat 5B, Green Shanta Tower, Mirpur-10, Dhaka",
        "emergency_phone": "+880 1819-876543",
        "photo_file": "driver_dk0882194m.jpg",
        "mrz_1": "IDBGD0882194M3<<<<<<<<<<<<<<<",
        "mrz_2": "9607204M3108148BGD<<<<<<<<<<<2",
        "mrz_3": "SHAKIB<<TANVIR<AHMED<<<<<<<<<<",
        "categories": [
            ("CLASS 1", "MOTORCYCLE ONLY", "Two-Wheeled Motor Vehicles (With/Without Gear)", "15-08-2021", "14-08-2031"),
        ]
    },
    {
        "dl_no": "DK0458912P",
        "dl_display": "DK0458912P00004",
        "name_en": "NUSRAT JAHAN CHOWDHURY",
        "name_bn": "নুসরাত জাহান চৌধুরী",
        "father": "DR. A. K. CHOWDHURY",
        "dob": "10 JAN 1998",
        "blood": "A+",
        "issue": "05 FEB 2022",
        "expiry": "04 FEB 2032",
        "type_bn": "অপেশাদার মোটর ড্রাইভিং লাইসেন্স",
        "type_en": "Non-professional Motor Driving Licence",
        "authority": "BRTA, DHAKA",
        "nid": "19982691122300056",
        "address": "Road 7, Block D, Bashundhara R/A, Dhaka",
        "emergency_phone": "+880 1912-334455",
        "photo_file": "driver_dk0458912p.jpg",
        "mrz_1": "IDBGD0458912P4<<<<<<<<<<<<<<<",
        "mrz_2": "9801108F3202048BGD<<<<<<<<<<<1",
        "mrz_3": "CHOWDHURY<<NUSRAT<JAHAN<<<<<<<",
        "categories": [
            ("CLASS 1", "MOTORCYCLE", "Two-Wheeled Motor Vehicles (With/Without Gear)", "05-02-2022", "04-02-2032"),
            ("CLASS 2", "LIGHT", "Motor Car, Jeep, Microbus (GVW < 2,500 kg)", "05-02-2022", "04-02-2032"),
        ]
    },
    {
        "dl_no": "CT0112233M",
        "dl_display": "CT0112233M00008",
        "name_en": "SYED FARHAN ALI",
        "name_bn": "সৈয়দ ফারহান আলী",
        "father": "SYED MOKBUL ALI",
        "dob": "11 MAY 1989",
        "blood": "AB+",
        "issue": "12 NOV 2019",
        "expiry": "11 NOV 2029",
        "type_bn": "পেশাদার মোটর ড্রাইভিং লাইসেন্স",
        "type_en": "Professional Motor Driving Licence",
        "authority": "BRTA, CHATTOGRAM",
        "nid": "19892695544100078",
        "address": "24 Agrabad Commercial Area, Chattogram",
        "emergency_phone": "+880 1610-998877",
        "photo_file": "driver_ct0112233m.jpg",
        "mrz_1": "IDBGD0112233M8<<<<<<<<<<<<<<<",
        "mrz_2": "8905112M2911118BGD<<<<<<<<<<<5",
        "mrz_3": "ALI<<SYED<FARHAN<<<<<<<<<<<<<<",
        "categories": [
            ("CLASS 2", "LIGHT", "Motor Car, Jeep, Microbus (GVW < 2,500 kg)", "12-11-2019", "11-11-2029"),
            ("CLASS 3", "MEDIUM", "Medium Motor Vehicle / Commercial Bus / Minibus", "12-11-2019", "11-11-2029"),
            ("CLASS 4", "PSV", "Public Service Vehicle & Passenger Transport", "12-11-2019", "11-11-2029"),
        ]
    },
    {
        "dl_no": "DK0319957L",
        "dl_display": "DK0319957L00009",
        "name_en": "MOHAMMAD TANVIR HOSSAIN",
        "name_bn": "মোহাম্মদ তানভীর হোসেন",
        "father": "MD. ALAMGIR HOSSAIN",
        "dob": "18 MAR 1988",
        "blood": "B+",
        "issue": "14 FEB 2019",
        "expiry": "13 FEB 2029",
        "type_bn": "অপেশাদার মোটর ড্রাইভিং লাইসেন্স",
        "type_en": "Non-professional Motor Driving Licence",
        "authority": "BRTA, DHAKA METRO-1",
        "nid": "19882691319957001",
        "address": "House 18, Road 4, Sector 7, Uttara, Dhaka-1230",
        "emergency_phone": "+880 1712-319957",
        "photo_file": "driver_dk0319957l.jpg",
        "mrz_1": "IDBGD0319957L9<<<<<<<<<<<<<<<",
        "mrz_2": "8803184M2902138BGD<<<<<<<<<<<7",
        "mrz_3": "HOSSAIN<<MOHAMMAD<TANVIR<<<<<<",
        "categories": [
            ("CLASS 1", "MOTORCYCLE", "Two-Wheeled Motor Vehicles (With/Without Gear)", "14-02-2019", "13-02-2029"),
            ("CLASS 2", "LIGHT", "Motor Car, Jeep, Microbus (GVW < 2,500 kg)", "14-02-2019", "13-02-2029"),
        ]
    },
    {
        "dl_no": "DK0552877M",
        "dl_display": "DK0552877M00012",
        "name_en": "MD. RIDOY HASAN",
        "name_bn": "মোঃ হৃদয় হাসান",
        "father": "MD. ABUL KASHEM HASAN",
        "dob": "12 AUG 2001",
        "blood": "O+",
        "issue": "10 MAY 2023",
        "expiry": "09 MAY 2033",
        "type_bn": "অপেশাদার মোটর ড্রাইভিং লাইসেন্স",
        "type_en": "Non-professional Motor Driving Licence",
        "authority": "BRTA, DHAKA METRO-2",
        "nid": "20012691552877004",
        "address": "House 24, Road 6, Mirpur-11, Dhaka-1216",
        "emergency_phone": "+880 1755-552877",
        "photo_file": "driver_dk0552877m.jpg",
        "mrz_1": "IDBGD0552877M2<<<<<<<<<<<<<<<",
        "mrz_2": "0108124M3305098BGD<<<<<<<<<<<3",
        "mrz_3": "HASAN<<MD<RIDOY<<<<<<<<<<<<<<<",
        "categories": [
            ("CLASS 1", "MOTORCYCLE ONLY", "Two-Wheeled Motor Vehicles (With/Without Gear)", "10-05-2023", "09-05-2033"),
        ]
    }
]

def generate_qr_b64(payload: str) -> str:
    enc = cv2.QRCodeEncoder_create()
    qr_matrix = enc.encode(payload)
    qr_resized = cv2.resize(qr_matrix, (100, 100), interpolation=cv2.INTER_NEAREST)
    qr_framed = cv2.copyMakeBorder(qr_resized, 5, 5, 5, 5, cv2.BORDER_CONSTANT, value=255)
    _, qr_buf = cv2.imencode(".png", qr_framed)
    return base64.b64encode(qr_buf).decode("utf-8")

def build_front_html(d: dict) -> str:
    photo_b64 = file_to_b64(os.path.join(LICENSES_DIR, d["photo_file"]))
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 768px;
    height: 503px;
    margin: 0;
    padding: 0;
    background: transparent;
    font-family: 'Segoe UI', Nirmala UI, Arial, sans-serif;
    overflow: hidden;
  }}
  .card {{
    position: relative;
    width: 768px;
    height: 503px;
    border-radius: 24px;
    background: linear-gradient(135deg, #FAFBF7 0%, #F5F9F4 45%, #EEF4ED 100%);
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    overflow: hidden;
    border: 2px solid #D1D5DB;
  }}

  /* Guilloche optical wavy security lines */
  .security-bg {{
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    pointer-events: none;
    background-image: 
      radial-gradient(ellipse at 15% 20%, rgba(180, 210, 230, 0.35) 0%, transparent 50%),
      radial-gradient(ellipse at 85% 75%, rgba(220, 200, 225, 0.4) 0%, transparent 50%),
      repeating-linear-gradient(45deg, rgba(160, 185, 175, 0.08) 0px, rgba(160, 185, 175, 0.08) 2px, transparent 2px, transparent 18px),
      repeating-linear-gradient(-45deg, rgba(160, 185, 175, 0.06) 0px, rgba(160, 185, 175, 0.06) 2px, transparent 2px, transparent 18px);
  }}

  /* National Martyrs' Memorial (জাতীয় স্মৃতিসৌধ) Silhouette Pylons */
  .monument-pylons {{
    position: absolute;
    right: 35px;
    bottom: 48px;
    width: 325px;
    height: 385px;
    pointer-events: none;
    opacity: 0.88;
  }}

  /* Hologram Metallic Triangle */
  .hologram-triangle {{
    position: absolute;
    top: 145px;
    right: 110px;
    width: 78px;
    height: 94px;
    z-index: 5;
    filter: drop-shadow(0 2px 5px rgba(185, 28, 28, 0.3));
  }}

  /* Header Container */
  .header {{
    position: relative;
    z-index: 10;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 24px 8px 24px;
  }}
  .header-left {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .header-left img {{
    width: 64px;
    height: 64px;
    border-radius: 50%;
  }}
  .header-titles {{
    display: flex;
    flex-direction: column;
    white-space: nowrap;
  }}
  .title-bn {{
    font-size: 20px;
    font-weight: 700;
    color: #111827;
    letter-spacing: -0.2px;
    line-height: 1.25;
  }}
  .title-en {{
    font-size: 14.5px;
    font-weight: 500;
    color: #374151;
    letter-spacing: 0.2px;
  }}
  .header-right {{
    display: flex;
    align-items: center;
    gap: 14px;
    text-align: right;
  }}
  .crest-titles {{
    display: flex;
    flex-direction: column;
    white-space: nowrap;
  }}
  .crest-bn {{
    font-size: 17.5px;
    font-weight: 700;
    color: #065F46;
    line-height: 1.25;
  }}
  .crest-en {{
    font-size: 13px;
    font-weight: 500;
    color: #374151;
  }}
  .header-right img {{
    width: 60px;
    height: 60px;
    border-radius: 50%;
  }}

  /* Body Content */
  .content {{
    position: relative;
    z-index: 10;
    display: flex;
    padding: 6px 24px 0 26px;
    gap: 26px;
  }}

  /* Photo Frame */
  .photo-container {{
    position: relative;
    width: 195px;
    height: 260px;
    flex-shrink: 0;
  }}
  .photo-frame {{
    width: 195px;
    height: 260px;
    border-radius: 12px;
    overflow: hidden;
    border: 3px solid #93C5FD;
    box-shadow: 0 4px 10px rgba(0,0,0,0.12);
    background: #E5E7EB;
  }}
  .photo-frame img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 15%;
  }}
  .watermark-seal {{
    position: absolute;
    bottom: 25px;
    right: -28px;
    width: 90px;
    height: 105px;
    opacity: 0.85;
    z-index: 12;
    pointer-events: none;
    mix-blend-mode: multiply;
  }}

  /* Data Grid */
  .details-container {{
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 7px;
    padding-top: 2px;
  }}
  .field-group {{
    display: flex;
    flex-direction: column;
  }}
  .field-label {{
    font-size: 13.5px;
    font-weight: 700;
    color: #7A2525; /* Authentic Bangladesh license label maroon */
    letter-spacing: 0.1px;
    line-height: 1.2;
    white-space: nowrap;
  }}
  .field-val {{
    font-size: 18.5px;
    font-weight: 700;
    color: #111827;
    letter-spacing: 0.2px;
    line-height: 1.25;
  }}
  .two-cols {{
    display: grid;
    grid-template-columns: 1.05fr 1.05fr;
    gap: 12px;
  }}

  /* Footer */
  .footer {{
    position: absolute;
    bottom: 14px;
    left: 0;
    right: 0;
    text-align: center;
    z-index: 10;
  }}
  .footer-text {{
    font-size: 21px;
    font-weight: 800;
    color: #991B1B;
    letter-spacing: 0.4px;
  }}
</style>
</head>
<body>
<div class="card">
  <!-- Guilloche Texture -->
  <div class="security-bg"></div>

  <!-- National Martyrs' Memorial (জাতীয় স্মৃতিসৌধ) SVG Silhouette -->
  <svg class="monument-pylons" viewBox="0 0 320 380">
    <defs>
      <linearGradient id="pylon-grad" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95" />
        <stop offset="70%" stop-color="#FBF8EE" stop-opacity="0.9" />
        <stop offset="100%" stop-color="#E5DCBE" stop-opacity="0.85" />
      </linearGradient>
    </defs>
    <!-- 7 Triangular Pairs of Stepped Monument Pylons -->
    <polygon points="10,380 38,380 38,210 10,230" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
    <polygon points="44,380 74,380 74,175 44,195" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
    <polygon points="80,380 114,380 114,140 80,160" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
    <polygon points="120,380 160,380 160,95 120,115" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
    <polygon points="166,380 208,380 208,55 166,75" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1.2" />
    <polygon points="214,380 250,380 250,115 214,135" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
    <polygon points="256,380 288,380 288,165 256,185" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
    <polygon points="294,380 318,380 318,220 294,235" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
  </svg>

  <!-- Holographic Triangle -->
  <img src="data:image/png;base64,{B64_HOLO}" class="hologram-triangle" />

  <!-- Header -->
  <div class="header">
    <div class="header-left">
      <img src="data:image/png;base64,{B64_BRTA}" />
      <div class="header-titles">
        <span class="title-bn">{d['type_bn']}</span>
        <span class="title-en">{d['type_en']}</span>
      </div>
    </div>
    <div class="header-right">
      <div class="crest-titles">
        <span class="crest-bn">গণপ্রজাতন্ত্রী বাংলাদেশ</span>
        <span class="crest-en">People's Republic of Bangladesh</span>
      </div>
      <img src="data:image/png;base64,{B64_CREST}" />
    </div>
  </div>

  <!-- Main Content -->
  <div class="content">
    <!-- Driver Photo with Watermark -->
    <div class="photo-container">
      <div class="photo-frame">
        <img src="data:image/jpeg;base64,{photo_b64}" />
      </div>
      <img src="data:image/png;base64,{B64_WM}" class="watermark-seal" />
    </div>

    <!-- Data Fields -->
    <div class="details-container">
      <div class="field-group">
        <span class="field-label">নাম / Name</span>
        <span class="field-val">{d['name_en']}</span>
      </div>

      <div class="field-group">
        <span class="field-label">জন্ম তারিখ / Date of Birth</span>
        <span class="field-val">{d['dob']}</span>
      </div>

      <div class="field-group">
        <span class="field-label">রক্তের গ্রুপ / Blood Group</span>
        <span class="field-val">{d['blood']}</span>
      </div>

      <div class="field-group">
        <span class="field-label">পিতা/স্বামী / Father/Husband</span>
        <span class="field-val">{d['father']}</span>
      </div>

      <div class="two-cols">
        <div class="field-group">
          <span class="field-label">প্রদান/নবায়ন / Issue/Renewal</span>
          <span class="field-val">{d['issue']}</span>
        </div>
        <div class="field-group">
          <span class="field-label">মেয়াদ / Validity</span>
          <span class="field-val">{d['expiry']}</span>
        </div>
      </div>

      <div class="two-cols">
        <div class="field-group">
          <span class="field-label">লাইসেন্স নং / Licence No.</span>
          <span class="field-val">{d['dl_display']}</span>
        </div>
        <div class="field-group">
          <span class="field-label">প্রদানকারী কর্তৃপক্ষ / Issuing Authority</span>
          <span class="field-val">{d['authority']}</span>
        </div>
      </div>
    </div>
  </div>

  <!-- Footer -->
  <div class="footer">
    <span class="footer-text">Bangladesh Road Transport Authority</span>
  </div>
</div>
</body>
</html>"""

def build_back_html(d: dict) -> str:
    qr_payload = f"BRTA:DL:{d['dl_no']}:{d['name_en']}:NID:{d['nid']}:VAL:{d['expiry']}"
    b64_qr = generate_qr_b64(qr_payload)

    cat_rows = ""
    for cat in d["categories"]:
        cat_rows += f"""
        <tr>
          <td>{cat[0]}</td>
          <td>{cat[1]}</td>
          <td>{cat[2]}</td>
          <td>{cat[3]}</td>
          <td>{cat[4]}</td>
        </tr>
        """

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 768px;
    height: 503px;
    margin: 0;
    padding: 0;
    background: transparent;
    font-family: 'Segoe UI', Nirmala UI, Arial, sans-serif;
    overflow: hidden;
  }}
  .card {{
    position: relative;
    width: 768px;
    height: 503px;
    border-radius: 24px;
    background: linear-gradient(135deg, #FAFBF8 0%, #F3F7F2 50%, #EBF1EA 100%);
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    overflow: hidden;
    border: 2px solid #D1D5DB;
  }}

  /* Magnetic Stripe */
  .mag-stripe {{
    width: 100%;
    height: 50px;
    margin-top: 18px;
    background: linear-gradient(180deg, #111827 0%, #1F2937 60%, #111827 100%);
    box-shadow: inset 0 1px 3px rgba(0,0,0,0.6);
  }}

  /* Content Body */
  .body-content {{
    padding: 12px 24px 8px 24px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }}

  /* Vehicle Categories Table */
  .category-table {{
    width: 100%;
    border-collapse: collapse;
    background: rgba(255,255,255,0.8);
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid #CBD5E1;
  }}
  .category-table th {{
    background: #065F46;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 700;
    padding: 5px 8px;
    text-align: left;
    letter-spacing: 0.3px;
  }}
  .category-table td {{
    padding: 5px 8px;
    font-size: 11.5px;
    color: #1F2937;
    border-bottom: 1px solid #E2E8F0;
    font-weight: 600;
  }}
  .category-table tr:last-child td {{
    border-bottom: none;
  }}

  /* Middle row: Address & Bio AFIS & QR */
  .middle-row {{
    display: flex;
    justify-content: space-between;
    gap: 16px;
    align-items: stretch;
  }}
  .address-box {{
    flex: 1;
    background: rgba(255,255,255,0.75);
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 8px 12px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }}
  .addr-label {{
    font-size: 11px;
    font-weight: 700;
    color: #7A2525;
  }}
  .addr-val {{
    font-size: 12.5px;
    font-weight: 600;
    color: #111827;
    line-height: 1.25;
  }}
  .fingerprint-box {{
    width: 86px;
    background: rgba(255,255,255,0.75);
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 4px;
  }}
  .fingerprint-svg {{
    width: 44px;
    height: 52px;
    fill: #065F46;
  }}
  .fp-caption {{
    font-size: 8.5px;
    font-weight: 700;
    color: #4B5563;
    text-align: center;
    margin-top: 3px;
  }}
  .qr-box {{
    width: 104px;
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 4px;
  }}
  .qr-box img {{
    width: 80px;
    height: 80px;
  }}
  .qr-caption {{
    font-size: 8.5px;
    font-weight: 700;
    color: #065F46;
    margin-top: 2px;
  }}

  /* Statutory Notice */
  .statutory-notice {{
    background: #FEF3C7;
    border-left: 3px solid #D97706;
    padding: 5px 10px;
    border-radius: 4px;
    font-size: 9.5px;
    color: #92400E;
    line-height: 1.35;
    font-weight: 600;
  }}

  /* Machine Readable Zone (MRZ) */
  .mrz-box {{
    background: #111827;
    border-radius: 6px;
    padding: 6px 14px;
    margin-top: 2px;
  }}
  .mrz-line {{
    font-family: 'Courier New', Courier, monospace;
    font-size: 13.5px;
    letter-spacing: 2px;
    color: #F3F4F6;
    font-weight: 700;
    line-height: 1.25;
  }}
</style>
</head>
<body>
<div class="card">
  <!-- Magnetic Stripe -->
  <div class="mag-stripe"></div>

  <div class="body-content">
    <!-- Authorized Vehicle Classes Table -->
    <table class="category-table">
      <thead>
        <tr>
          <th>CLASS</th>
          <th>CATEGORY</th>
          <th>VEHICLE TYPE</th>
          <th>ISSUE DATE</th>
          <th>VALIDITY</th>
        </tr>
      </thead>
      <tbody>
        {cat_rows}
      </tbody>
    </table>

    <!-- Middle Row: Address + Fingerprint + QR -->
    <div class="middle-row">
      <div class="address-box">
        <span class="addr-label">স্থায়ী ঠিকানা / PERMANENT ADDRESS</span>
        <span class="addr-val">{d['address']}</span>
        <span class="addr-label" style="margin-top: 3px;">জাতীয় পরিচয়পত্র নং / NID NO.</span>
        <span class="addr-val">{d['nid']}</span>
        <span class="addr-label" style="margin-top: 3px;">জরুরী যোগাযোগ / EMERGENCY CONTACT</span>
        <span class="addr-val">{d['emergency_phone']} (BLOOD GROUP: {d['blood']} POSITIVE)</span>
      </div>

      <div class="fingerprint-box">
        <svg class="fingerprint-svg" viewBox="0 0 24 24">
          <path d="M17.81 4.47c-.08 0-.16-.02-.23-.06C15.66 3.42 14 3 12.01 3c-1.98 0-3.86.47-5.57 1.41-.24.13-.54.04-.68-.2-.13-.24-.04-.55.2-.68C7.82 2.52 9.86 2 12.01 2c2.13 0 3.99.47 5.92 1.5.24.13.33.43.2.67-.09.19-.21.3-.32.3zM3.65 9.63c-.09 0-.19-.02-.28-.07-.24-.13-.32-.43-.2-.68 1.43-2.73 3.73-4.57 6.64-5.32.26-.07.53.09.6.35.07.26-.09.53-.35.6-2.67.69-4.78 2.38-6.1 4.88-.07.16-.2.24-.31.24zm16.7 0c-.12 0-.24-.08-.31-.24-1.32-2.5-3.43-4.19-6.1-4.88-.26-.07-.42-.34-.35-.6.07-.26.34-.42.6-.35 2.91.75 5.21 2.59 6.64 5.32.12.25.04.55-.2.68-.09.05-.19.07-.28.07zM12 7c-2.76 0-5 2.24-5 5 0 .28.22.5.5.5s.5-.22.5-.5c0-2.21 1.79-4 4-4s4 1.79 4 4c0 3.31-2.69 6-6 6-.55 0-1-.45-1-1 0-.28-.22-.5-.5-.5s-.5.22-.5.5c0 1.1.9 2 2 2 3.86 0 7-3.14 7-7 0-2.76-2.24-5-5-5zm-3.5 5c0-.83.67-1.5 1.5-1.5s1.5.67 1.5 1.5c0 1.93 1.57 3.5 3.5 3.5.28 0 .5-.22.5-.5s-.22-.5-.5-.5c-1.38 0-2.5-1.12-2.5-2.5 0-1.38-1.12-2.5-2.5-2.5S7.5 10.62 7.5 12c0 2.21 1.79 4 4 4 .28 0 .5-.22.5-.5s-.22-.5-.5-.5c-1.65 0-3-1.35-3-3z"/>
        </svg>
        <span class="fp-caption">AFIS 10-PRINT VERIFIED</span>
      </div>

      <div class="qr-box">
        <img src="data:image/png;base64,{b64_qr}" />
        <span class="qr-caption">BRTA DL CHECK</span>
      </div>
    </div>

    <!-- Statutory Notice -->
    <div class="statutory-notice">
      এই কার্ডটি গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সম্পত্তি। পাওয়া গেলে নিকটস্থ থানা বা বিআরটিএ অফিসে জমা দিন।<br>
      This card is the property of the People's Republic of Bangladesh. If found, please return to any Police Station or nearest BRTA office.
    </div>

    <!-- Machine Readable Zone (MRZ) -->
    <div class="mrz-box">
      <div class="mrz-line">{d['mrz_1'].ljust(30, '<').replace('<', '&lt;')}</div>
      <div class="mrz-line">{d['mrz_2'].ljust(30, '<').replace('<', '&lt;')}</div>
      <div class="mrz-line">{d['mrz_3'].ljust(30, '<').replace('<', '&lt;')}</div>
    </div>
  </div>
</div>
</body>
</html>"""

def render_html_to_png(html_content: str, out_png_path: str):
    temp_html = out_png_path.replace(".png", "_temp.html")
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html_content)

    cmd = [
        EDGE_PATH,
        "--headless",
        "--disable-gpu",
        "--window-size=768,503",
        f"--screenshot={out_png_path}",
        f"file:///{os.path.abspath(temp_html)}"
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    if os.path.exists(temp_html):
        os.remove(temp_html)

def main():
    print("Generating authentic photographic PNG driving license cards...")
    for d in DRIVERS:
        key = d["dl_no"].lower()
        front_png = os.path.join(LICENSES_DIR, f"license_{key}_front.png")
        back_png = os.path.join(LICENSES_DIR, f"license_{key}_back.png")

        print(f" -> Rendering Front: {d['name_en']} ({d['dl_no']})...")
        front_html = build_front_html(d)
        render_html_to_png(front_html, front_png)

        print(f" -> Rendering Back: {d['name_en']} ({d['dl_no']})...")
        back_html = build_back_html(d)
        render_html_to_png(back_html, back_png)

    print("All authentic Bangladesh driving licenses generated successfully in PNG format!")

if __name__ == "__main__":
    main()
