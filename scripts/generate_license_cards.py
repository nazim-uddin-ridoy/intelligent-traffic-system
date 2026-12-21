"""
Generates authentic Bangladesh BRTA Smart Card Driving Licenses (Front & Back) in SVG format.
Conforms to ISO/IEC 7816 ID-1 CR80 smart card specifications matching media_1793225731795.png.
"""
import os
import base64
import cv2

LICENSES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "assets", "licenses")
os.makedirs(LICENSES_DIR, exist_ok=True)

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
    }
]

def generate_qr_b64(payload: str) -> str:
    enc = cv2.QRCodeEncoder_create()
    qr_matrix = enc.encode(payload)
    qr_resized = cv2.resize(qr_matrix, (100, 100), interpolation=cv2.INTER_NEAREST)
    qr_framed = cv2.copyMakeBorder(qr_resized, 5, 5, 5, 5, cv2.BORDER_CONSTANT, value=255)
    _, qr_buf = cv2.imencode(".png", qr_framed)
    return base64.b64encode(qr_buf).decode("utf-8")

def generate_front_svg(d: dict) -> str:
    photo_b64 = file_to_b64(os.path.join(LICENSES_DIR, d["photo_file"]))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 768 503" width="100%" height="100%">
  <defs>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FAFBF7" />
      <stop offset="45%" stop-color="#F5F9F4" />
      <stop offset="100%" stop-color="#EEF4ED" />
    </linearGradient>

    <linearGradient id="pylon-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95" />
      <stop offset="70%" stop-color="#FBF8EE" stop-opacity="0.9" />
      <stop offset="100%" stop-color="#E5DCBE" stop-opacity="0.85" />
    </linearGradient>

    <!-- Diamond Security Pattern -->
    <pattern id="sec-grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M9,9 L15,15" stroke="rgba(160, 185, 175, 0.12)" stroke-width="1.2" />
    </pattern>

    <clipPath id="card-clip">
      <rect x="0" y="0" width="768" height="503" rx="24" />
    </clipPath>
    <clipPath id="photo-clip">
      <rect x="30" y="115" width="195" height="260" rx="12" />
    </clipPath>
  </defs>

  <!-- Card Base -->
  <g clip-path="url(#card-clip)">
    <rect x="0" y="0" width="768" height="503" fill="url(#bg-grad)" stroke="#D1D5DB" stroke-width="2" />
    <rect x="0" y="0" width="768" height="503" fill="url(#sec-grid)" />

    <!-- National Martyrs' Memorial 7 Monument Pylons -->
    <g transform="translate(410, 48)">
      <polygon points="10,380 38,380 38,210 10,230" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
      <polygon points="44,380 74,380 74,175 44,195" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
      <polygon points="80,380 114,380 114,140 80,160" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
      <polygon points="120,380 160,380 160,95 120,115" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
      <polygon points="166,380 208,380 208,55 166,75" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1.2" />
      <polygon points="214,380 250,380 250,115 214,135" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
      <polygon points="256,380 288,380 288,165 256,185" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
      <polygon points="294,380 318,380 318,220 294,235" fill="url(#pylon-grad)" stroke="#D6CCA9" stroke-width="1" />
    </g>

    <!-- Holographic Red Foil Triangle -->
    <image href="data:image/png;base64,{B64_HOLO}" x="578" y="145" width="78" height="94" />

    <!-- Top Header Left: BRTA Logo & Titles -->
    <image href="data:image/png;base64,{B64_BRTA}" x="24" y="16" width="64" height="64" />
    <text x="98" y="38" font-family="'Segoe UI', Nirmala UI, Arial, sans-serif" font-size="20" font-weight="700" fill="#111827">{d['type_bn']}</text>
    <text x="98" y="58" font-family="'Segoe UI', Arial, sans-serif" font-size="14.5" font-weight="500" fill="#374151">{d['type_en']}</text>

    <!-- Top Header Right: Bangladesh Crest & Titles -->
    <text x="665" y="38" text-anchor="end" font-family="'Segoe UI', Nirmala UI, Arial, sans-serif" font-size="17.5" font-weight="700" fill="#065F46">গণপ্রজাতন্ত্রী বাংলাদেশ</text>
    <text x="665" y="58" text-anchor="end" font-family="'Segoe UI', Arial, sans-serif" font-size="13" font-weight="500" fill="#374151">People's Republic of Bangladesh</text>
    <image href="data:image/png;base64,{B64_CREST}" x="682" y="16" width="60" height="60" />

    <!-- Driver Photograph -->
    <rect x="28" y="113" width="199" height="264" rx="14" fill="#E5E7EB" stroke="#93C5FD" stroke-width="3" />
    <image href="data:image/jpeg;base64,{photo_b64}" x="30" y="115" width="195" height="260" preserveAspectRatio="xMidYMid slice" clip-path="url(#photo-clip)" />
    <!-- BRTA Watermark Seal -->
    <image href="data:image/png;base64,{B64_WM}" x="160" y="240" width="90" height="105" opacity="0.85" />

    <!-- Data Fields Block -->
    <g transform="translate(250, 112)">
      <!-- Name -->
      <text x="0" y="14" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">নাম / Name</text>
      <text x="0" y="36" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['name_en']}</text>

      <!-- DOB -->
      <text x="0" y="66" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">জন্ম তারিখ / Date of Birth</text>
      <text x="0" y="88" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['dob']}</text>

      <!-- Blood -->
      <text x="0" y="118" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">রক্তের গ্রুপ / Blood Group</text>
      <text x="0" y="140" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['blood']}</text>

      <!-- Father -->
      <text x="0" y="170" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">পিতা/স্বামী / Father/Husband</text>
      <text x="0" y="192" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['father']}</text>

      <!-- Issue & Validity -->
      <text x="0" y="222" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">প্রদান/নবায়ন / Issue/Renewal</text>
      <text x="0" y="244" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['issue']}</text>

      <text x="245" y="222" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">মেয়াদ / Validity</text>
      <text x="245" y="244" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['expiry']}</text>

      <!-- DL No & Authority -->
      <text x="0" y="274" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">লাইসেন্স নং / Licence No.</text>
      <text x="0" y="296" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['dl_display']}</text>

      <text x="245" y="274" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="13.5" font-weight="700" fill="#7A2525">প্রদানকারী কর্তৃপক্ষ / Issuing Authority</text>
      <text x="245" y="296" font-family="'Segoe UI', Arial, sans-serif" font-size="18.5" font-weight="700" fill="#111827">{d['authority']}</text>
    </g>

    <!-- Bottom Footer -->
    <text x="384" y="475" text-anchor="middle" font-family="'Segoe UI', Arial, sans-serif" font-size="21" font-weight="800" fill="#991B1B">Bangladesh Road Transport Authority</text>
  </g>
</svg>'''

def generate_back_svg(d: dict) -> str:
    qr_payload = f"BRTA:DL:{d['dl_no']}:{d['name_en']}:NID:{d['nid']}:VAL:{d['expiry']}"
    b64_qr = generate_qr_b64(qr_payload)

    cat_rows_svg = ""
    y_row = 102
    for cat in d["categories"]:
        cat_rows_svg += f'''
        <rect x="24" y="{y_row - 14}" width="720" height="24" fill="rgba(255,255,255,0.7)" stroke="#E2E8F0" stroke-width="1" />
        <text x="34" y="{y_row + 2}" font-family="'Segoe UI', sans-serif" font-size="11.5" font-weight="600" fill="#1F2937">{cat[0]}</text>
        <text x="110" y="{y_row + 2}" font-family="'Segoe UI', sans-serif" font-size="11.5" font-weight="600" fill="#1F2937">{cat[1]}</text>
        <text x="230" y="{y_row + 2}" font-family="'Segoe UI', sans-serif" font-size="11.5" font-weight="600" fill="#1F2937">{cat[2]}</text>
        <text x="560" y="{y_row + 2}" font-family="'Segoe UI', sans-serif" font-size="11.5" font-weight="600" fill="#1F2937">{cat[3]}</text>
        <text x="650" y="{y_row + 2}" font-family="'Segoe UI', sans-serif" font-size="11.5" font-weight="600" fill="#1F2937">{cat[4]}</text>
        '''
        y_row += 24

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 768 503" width="100%" height="100%">
  <defs>
    <linearGradient id="bg-back-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FAFBF8" />
      <stop offset="50%" stop-color="#F3F7F2" />
      <stop offset="100%" stop-color="#EBF1EA" />
    </linearGradient>
    <clipPath id="card-back-clip">
      <rect x="0" y="0" width="768" height="503" rx="24" />
    </clipPath>
  </defs>

  <g clip-path="url(#card-back-clip)">
    <rect x="0" y="0" width="768" height="503" fill="url(#bg-back-grad)" stroke="#D1D5DB" stroke-width="2" />

    <!-- Magnetic Stripe -->
    <rect x="0" y="18" width="768" height="50" fill="#111827" />

    <!-- Categories Table Header -->
    <rect x="24" y="78" width="720" height="22" rx="4" fill="#065F46" />
    <text x="34" y="93" font-family="'Segoe UI', sans-serif" font-size="11" font-weight="700" fill="#FFFFFF">CLASS</text>
    <text x="110" y="93" font-family="'Segoe UI', sans-serif" font-size="11" font-weight="700" fill="#FFFFFF">CATEGORY</text>
    <text x="230" y="93" font-family="'Segoe UI', sans-serif" font-size="11" font-weight="700" fill="#FFFFFF">VEHICLE TYPE</text>
    <text x="560" y="93" font-family="'Segoe UI', sans-serif" font-size="11" font-weight="700" fill="#FFFFFF">ISSUE DATE</text>
    <text x="650" y="93" font-family="'Segoe UI', sans-serif" font-size="11" font-weight="700" fill="#FFFFFF">VALIDITY</text>

    <!-- Table Rows -->
    {cat_rows_svg}

    <!-- Middle Row: Address Box -->
    <g transform="translate(24, 195)">
      <rect x="0" y="0" width="480" height="110" rx="8" fill="rgba(255,255,255,0.75)" stroke="#CBD5E1" stroke-width="1" />
      <text x="12" y="20" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="11" font-weight="700" fill="#7A2525">স্থায়ী ঠিকানা / PERMANENT ADDRESS</text>
      <text x="12" y="38" font-family="'Segoe UI', sans-serif" font-size="12.5" font-weight="600" fill="#111827">{d['address']}</text>
      <text x="12" y="58" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="11" font-weight="700" fill="#7A2525">জাতীয় পরিচয়পত্র নং / NID NO.</text>
      <text x="12" y="76" font-family="'Segoe UI', sans-serif" font-size="12.5" font-weight="600" fill="#111827">{d['nid']}</text>
      <text x="12" y="94" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="11" font-weight="700" fill="#7A2525">জরুরী যোগাযোগ / EMERGENCY CONTACT</text>
      <text x="250" y="94" font-family="'Segoe UI', sans-serif" font-size="12" font-weight="600" fill="#111827">{d['emergency_phone']} (BLOOD: {d['blood']})</text>
    </g>

    <!-- Fingerprint Box -->
    <g transform="translate(520, 195)">
      <rect x="0" y="0" width="86" height="110" rx="8" fill="rgba(255,255,255,0.75)" stroke="#CBD5E1" stroke-width="1" />
      <path d="M43,30 C35,30 29,36 29,44 C29,52 35,58 43,58 C51,58 57,52 57,44 C57,36 51,30 43,30 Z M43,36 C47.4,36 51,39.6 51,44 C51,48.4 47.4,52 43,52 C38.6,52 35,48.4 35,44 C35,39.6 38.6,36 43,36 Z" fill="#065F46" />
      <text x="43" y="98" text-anchor="middle" font-family="'Segoe UI', sans-serif" font-size="8.5" font-weight="700" fill="#4B5563">AFIS 10-PRINT</text>
    </g>

    <!-- QR Box -->
    <g transform="translate(620, 195)">
      <rect x="0" y="0" width="124" height="110" rx="8" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1" />
      <image href="data:image/png;base64,{b64_qr}" x="12" y="8" width="100" height="85" />
      <text x="62" y="102" text-anchor="middle" font-family="'Segoe UI', sans-serif" font-size="8.5" font-weight="700" fill="#065F46">BRTA DL CHECK</text>
    </g>

    <!-- Statutory Notice -->
    <g transform="translate(24, 320)">
      <rect x="0" y="0" width="720" height="38" rx="4" fill="#FEF3C7" stroke="#D97706" stroke-width="1" />
      <text x="12" y="16" font-family="'Segoe UI', Nirmala UI, sans-serif" font-size="10.5" font-weight="600" fill="#92400E">এই কার্ডটি গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সম্পত্তি। পাওয়া গেলে নিকটস্থ থানা বা বিআরটিএ অফিসে জমা দিন।</text>
      <text x="12" y="30" font-family="'Segoe UI', sans-serif" font-size="9.5" font-weight="600" fill="#92400E">This card is the property of the People's Republic of Bangladesh. If found, please return to any Police Station or nearest BRTA office.</text>
    </g>

    <!-- Machine Readable Zone (MRZ) -->
    <g transform="translate(24, 372)">
      <rect x="0" y="0" width="720" height="66" rx="6" fill="#111827" />
      <text x="20" y="22" font-family="'Courier New', Courier, monospace" font-size="14.5" font-weight="700" fill="#F3F4F6" letter-spacing="2">{d['mrz_1'].ljust(30, '<')}</text>
      <text x="20" y="42" font-family="'Courier New', Courier, monospace" font-size="14.5" font-weight="700" fill="#F3F4F6" letter-spacing="2">{d['mrz_2'].ljust(30, '<')}</text>
      <text x="20" y="60" font-family="'Courier New', Courier, monospace" font-size="14.5" font-weight="700" fill="#F3F4F6" letter-spacing="2">{d['mrz_3'].ljust(30, '<')}</text>
    </g>
  </g>
</svg>'''

def main():
    print("Generating authentic Bangladesh driving license SVG cards...")
    for d in DRIVERS:
        key = d["dl_no"].lower()
        front_svg = os.path.join(LICENSES_DIR, f"license_{key}_front.svg")
        back_svg = os.path.join(LICENSES_DIR, f"license_{key}_back.svg")

        print(f" -> Saving Front SVG: {d['name_en']} ({d['dl_no']})...")
        with open(front_svg, "w", encoding="utf-8") as f:
            f.write(generate_front_svg(d))

        print(f" -> Saving Back SVG: {d['name_en']} ({d['dl_no']})...")
        with open(back_svg, "w", encoding="utf-8") as f:
            f.write(generate_back_svg(d))

    print("All authentic Bangladesh driving license SVG cards generated successfully!")

if __name__ == "__main__":
    main()
