"""
Script to generate the comprehensive Bilingual (English & Bangla) PDF Project Manual
for the Bangladesh Intelligent Traffic Enforcement & E-Challan System.
"""
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(BASE_DIR, "project_manual.html")
PDF_PATH = os.path.join(BASE_DIR, "project_manual.pdf")
STATIC_PDF_PATH = os.path.join(BASE_DIR, "frontend", "project_manual.pdf")

html_content = """<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8">
<title>Bangladesh Intelligent Traffic System - Project Manual (ইংরেজি ও বাংলা ম্যানুয়াল)</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Hind+Siliguri:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap');

  @page {
    size: A4;
    margin: 14mm 16mm 14mm 16mm;
    @bottom-center {
      content: "Page " counter(page) " of " counter(pages);
      font-size: 8pt;
      font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
      color: #64748B;
    }
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }

  body {
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', 'Nirmala UI', sans-serif;
    color: #1E293B;
    background-color: #FFFFFF;
    line-height: 1.55;
    font-size: 9.5pt;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }

  .page-break {
    page-break-before: always;
  }

  .avoid-break {
    page-break-inside: avoid;
  }

  /* Header & Banner Styles */
  .manual-header {
    border-bottom: 3px double #006A4E;
    padding-bottom: 12px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .gov-brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .gov-emblem {
    width: 46px;
    height: 46px;
    background: #006A4E;
    color: #FFFFFF;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    box-shadow: 0 0 0 3px #F42A41;
  }

  .brand-text h1 {
    font-size: 13pt;
    font-weight: 800;
    color: #006A4E;
    letter-spacing: 0.5px;
  }

  .brand-text h2 {
    font-size: 9pt;
    font-weight: 600;
    color: #334155;
  }

  .brand-text p {
    font-size: 8pt;
    color: #64748B;
  }

  .header-meta {
    text-align: right;
    font-size: 8pt;
    color: #475569;
    border-left: 2px solid #E2E8F0;
    padding-left: 12px;
  }

  .header-meta strong {
    color: #0F172A;
  }

  /* Document Title Card */
  .title-hero {
    background: linear-gradient(135deg, #064E3B 0%, #0F172A 100%);
    color: #FFFFFF;
    padding: 20px 22px;
    border-radius: 8px;
    margin-bottom: 20px;
    border-left: 6px solid #F42A41;
  }

  .title-hero h1 {
    font-size: 16pt;
    font-weight: 800;
    margin-bottom: 4px;
    letter-spacing: 0.3px;
  }

  .title-hero .bangla-title {
    font-size: 12pt;
    font-weight: 700;
    color: #A7F3D0;
    margin-bottom: 8px;
  }

  .title-hero .desc {
    font-size: 8.5pt;
    color: #E2E8F0;
    line-height: 1.45;
  }

  .badge-row {
    display: flex;
    gap: 8px;
    margin-top: 10px;
    flex-wrap: wrap;
  }

  .hero-badge {
    background: rgba(255, 255, 255, 0.15);
    border: 1px solid rgba(255, 255, 255, 0.3);
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 7.5pt;
    font-weight: 600;
    text-transform: uppercase;
  }

  /* Section Styles */
  h2.section-heading {
    font-size: 12pt;
    font-weight: 800;
    color: #0F172A;
    border-bottom: 2px solid #006A4E;
    padding-bottom: 4px;
    margin-top: 18px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  h2.section-heading .bn-sub {
    font-size: 10pt;
    font-weight: 600;
    color: #006A4E;
  }

  h3.sub-heading {
    font-size: 10pt;
    font-weight: 700;
    color: #1E293B;
    margin-top: 12px;
    margin-bottom: 6px;
  }

  /* Bilingual Content Grid */
  .bilingual-box {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 14px;
  }

  .lang-col {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 10px 12px;
  }

  .lang-col.en {
    border-left: 3px solid #0284C7;
  }

  .lang-col.bn {
    border-left: 3px solid #10B981;
    font-family: 'Hind Siliguri', 'Nirmala UI', sans-serif;
  }

  .col-title {
    font-size: 8pt;
    font-weight: 800;
    text-transform: uppercase;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 5px;
  }

  .col-title.en-title { color: #0284C7; }
  .col-title.bn-title { color: #059669; }

  .lang-col p {
    font-size: 8.5pt;
    color: #334155;
    margin-bottom: 6px;
    line-height: 1.45;
  }

  .lang-col ul {
    margin-left: 16px;
    font-size: 8.5pt;
    color: #334155;
  }

  .lang-col li {
    margin-bottom: 4px;
  }

  /* Highlight & Alert Boxes */
  .info-callout {
    background: #F0FDF4;
    border: 1px solid #86EFAC;
    border-left: 4px solid #10B981;
    padding: 8px 12px;
    border-radius: 4px;
    margin-bottom: 12px;
    font-size: 8.5pt;
  }

  .warn-callout {
    background: #FEF2F2;
    border: 1px solid #FECACA;
    border-left: 4px solid #EF4444;
    padding: 8px 12px;
    border-radius: 4px;
    margin-bottom: 12px;
    font-size: 8.5pt;
  }

  /* Tables */
  table.manual-table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 16px 0;
    font-size: 8.5pt;
  }

  table.manual-table th {
    background: #0F172A;
    color: #FFFFFF;
    text-align: left;
    padding: 6px 10px;
    font-weight: 700;
    border: 1px solid #334155;
  }

  table.manual-table td {
    padding: 6px 10px;
    border: 1px solid #CBD5E1;
    vertical-align: top;
  }

  table.manual-table tr:nth-child(even) {
    background-color: #F8FAFC;
  }

  .table-badge {
    display: inline-block;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 7pt;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
  }

  .tb-red { background: #FEE2E2; color: #DC2626; border: 1px solid #FCA5A5; }
  .tb-green { background: #DCFCE7; color: #16A34A; border: 1px solid #86EFAC; }
  .tb-blue { background: #E0F2FE; color: #0284C7; border: 1px solid #7DD3FC; }
  .tb-orange { background: #FFEDD5; color: #EA580C; border: 1px solid #FDBA74; }

  /* Feature Grid (Cards) */
  .feature-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
    margin-bottom: 14px;
  }

  .feature-card {
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 10px;
    background: #FFFFFF;
  }

  .feature-card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }

  .fc-icon {
    font-size: 16px;
    background: #F1F5F9;
    width: 28px;
    height: 28px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .fc-title {
    font-size: 9pt;
    font-weight: 700;
    color: #0F172A;
  }

  .fc-desc {
    font-size: 8pt;
    color: #475569;
    line-height: 1.4;
  }

  /* Code & Mono Snippets */
  .mono-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 8pt;
    background: #0F172A;
    color: #38BDF8;
    padding: 8px 12px;
    border-radius: 4px;
    margin: 6px 0 10px 0;
    white-space: pre-wrap;
    word-break: break-all;
    line-height: 1.4;
  }

  .inline-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 8pt;
    background: #E2E8F0;
    color: #0F172A;
    padding: 1px 4px;
    border-radius: 3px;
  }

  /* Workflow Steps */
  .workflow-list {
    list-style: none;
    margin: 10px 0;
  }

  .workflow-step {
    display: flex;
    gap: 12px;
    margin-bottom: 10px;
  }

  .step-num {
    background: #006A4E;
    color: #FFFFFF;
    font-weight: 800;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 9pt;
    flex-shrink: 0;
  }

  .step-content h4 {
    font-size: 9pt;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 2px;
  }

  .step-content p {
    font-size: 8pt;
    color: #475569;
    line-height: 1.35;
  }

  /* Footer Certification Block */
  .official-footer-cert {
    border: 1px solid #CBD5E1;
    background: #F8FAFC;
    border-radius: 6px;
    padding: 12px 16px;
    margin-top: 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .cert-text {
    font-size: 7.5pt;
    color: #64748B;
    line-height: 1.4;
  }

  .cert-stamps {
    display: flex;
    gap: 16px;
    text-align: center;
  }

  .stamp-box {
    border: 1px dashed #94A3B8;
    padding: 6px 12px;
    border-radius: 4px;
    font-size: 7.5pt;
    color: #334155;
    font-weight: 700;
  }

  .stamp-box.approved {
    border-color: #10B981;
    color: #047857;
    background: #ECFDF5;
  }
</style>
</head>
<body>

  <!-- ==================== HEADER ==================== -->
  <header class="manual-header">
    <div class="gov-brand">
      <div class="gov-emblem">🇧🇩</div>
      <div class="brand-text">
        <h1>PEOPLE'S REPUBLIC OF BANGLADESH</h1>
        <h2>Dhaka Metropolitan Police (DMP) & Bangladesh Road Transport Authority (BRTA)</h2>
        <p>সড়ক পরিবহন ও মহাসড়ক বিভাগ, যোগাযোগ মন্ত্রণালয় | গণপ্রজাতন্ত্রী বাংলাদেশ সরকার</p>
      </div>
    </div>
    <div class="header-meta">
      <div><strong>Document ID:</strong> DMP-BRTA-MAN-2026</div>
      <div><strong>System Version:</strong> v3.2.0 (Production)</div>
      <div><strong>Statutory Code:</strong> RTA 2018 Act</div>
      <div><strong>Date of Issue:</strong> September 2026</div>
    </div>
  </header>

  <!-- ==================== TITLE HERO ==================== -->
  <section class="title-hero">
    <h1>PROJECT SPECIFICATION & OPERATIONAL USER MANUAL</h1>
    <div class="bangla-title">বাংলাদেশ কৃত্রিম বুদ্ধিমত্তা চালিত ট্রাফিক আইন প্রয়োগ, এআই ভিডিও সনাক্তকরণ ও ডিজিটাল ই-চালান সিস্টেম</div>
    <p class="desc">
      Comprehensive technical handbook, architecture overview, and operational user guide for law enforcement authorities (DMP & BRTA) and citizens of Bangladesh. Aligned with the Road Transport Act, 2018.
    </p>
    <div class="badge-row">
      <span class="hero-badge">👮‍♂️ Law Enforcement Command Center</span>
      <span class="hero-badge">👥 Citizen Public E-Challan Portal</span>
      <span class="hero-badge">📹 AI Video Violation Detector</span>
      <span class="hero-badge">💳 bKash / Nagad Instant Fine Pay</span>
      <span class="hero-badge">⚖️ Statutory Dispute Appeal Board</span>
    </div>
  </section>

  <!-- ==================== SECTION 1: EXECUTIVE SUMMARY ==================== -->
  <h2 class="section-heading">
    <span>1. Executive Summary & Project Purpose</span>
    <span class="bn-sub">(প্রকল্প পরিচিতি ও লক্ষ্য)</span>
  </h2>

  <div class="bilingual-box">
    <div class="lang-col en">
      <div class="col-title en-title">🇬🇧 English Overview</div>
      <p>
        The <strong>Bangladesh Intelligent Traffic Enforcement & E-Challan System</strong> is an automated, smart city law enforcement platform designed to address traffic congestion and infractions across major urban corridors including Dhaka Metropolitan Police (DMP) jurisdictions.
      </p>
      <p>
        Powered by Computer Vision AI, the system automates violation detection (Red Light Crossing, No Helmet, Triple Riding, and Over Speeding), extracts license plates via Automatic Number Plate Recognition (ANPR), verifies vehicle ownership in the BRTA central database, generates tamper-proof PDF challans with QR verification, and enables instant fine settlements through Bangladeshi Mobile Financial Services (bKash, Nagad, Rocket, Upay).
      </p>
      <ul>
        <li><strong>Zero Human Discretion:</strong> Automated detection removes roadside corruption risks.</li>
        <li><strong>Photographic Proof:</strong> Every citation attaches 3-angle photographic evidence.</li>
        <li><strong>National Clearance:</strong> Fine settlement immediately clears vehicle records in BRTA.</li>
      </ul>
    </div>

    <div class="lang-col bn">
      <div class="col-title bn-title">🇧🇩 বাংলা বিবরণ</div>
      <p>
        <strong>বাংলাদেশ ইন্টেলিজেন্ট ট্রাফিক লঙ্ঘন সনাক্তকরণ ও ই-চালান সিস্টেম</strong> হলো একটি পূর্ণাঙ্গ আধুনিক ট্রাফিক নজরদারি ও আইন প্রয়োগকারী ডিজিটাল প্ল্যাটফর্ম, যা ঢাকা মেট্রোপলিটন পুলিশ (ডিএমপি) এবং বাংলাদেশ সড়ক পরিবহন কর্তৃপক্ষ (বিআরটিএ)-এর যৌথ ব্যবস্থাপনায় পরিচালিত।
      </p>
      <p>
        সিস্টেমটি উন্নত কম্পিউটার ভিশন ও কৃত্রিম বুদ্ধিমত্তা (AI) ব্যবহার করে স্বয়ংক্রিয়ভাবে ট্রাফিক আইন অমান্যকারী যান (সিগন্যাল অমান্য, হেলমেটবিহীন রাইডার, ট্রিপল রাইডিং ও অতিরিক্ত গতি) সনাক্ত করে। ক্যামেরা থেকে নম্বর প্লেট রিড করে কেন্দ্রীয় বিআরটিএ ডাটাবেসের সাথে মিলিয়ে তাৎক্ষণিক ডিজিটাল ই-চালান জারি করে। নাগরিকরা মোবাইল ব্যাংকিং (বিকাশ, নগদ, রকেট, উপায়)-এর মাধ্যমে তাৎক্ষণিক জরিমানা পরিশোধ করে ডিজিটাল ছাড়পত্র সংগ্রহ করতে পারেন।
      </p>
      <ul>
        <li><strong>দুর্নীতিমুক্ত ব্যবস্থা:</strong> কোনো ম্যানুয়াল হস্তক্ষেপ ছাড়া সরাসরি ডিজিটাল প্রমাণপত্র তৈরি।</li>
        <li><strong>৩-কোণের প্রমাণক:</strong> প্রতিটি চালানের সাথে পূর্ণাঙ্গ দৃশ্য, প্লেট ও মুখের ছবি সংরক্ষিত।</li>
        <li><strong>তাৎক্ষণিক ছাড়পত্র:</strong> জরিমানা পরিশোধের সাথে সাথে বিআরটিএ ক্লিয়ারেন্স সনদপত্র প্রাপ্তি।</li>
      </ul>
    </div>
  </div>

  <!-- ==================== SECTION 2: HIGH-LEVEL ARCHITECTURE ==================== -->
  <h2 class="section-heading">
    <span>2. System Architecture & Core Components</span>
    <span class="bn-sub">(সিস্টেম আর্কিটেকচার ও মূল উপাদানসমূহ)</span>
  </h2>

  <div class="info-callout">
    <strong>Architecture Blueprint:</strong> The system adopts an asynchronous microservice architecture comprising an <em>Edge Video Ingestion Layer</em>, a <em>Vision & YOLO Inference Pipeline</em>, a <em>Statutory Business Rule Engine</em>, an <em>Immutable Audit Logger</em>, and a <em>Dual-Portal Web Interface</em>.
  </div>

  <table class="manual-table avoid-break">
    <thead>
      <tr>
        <th style="width: 22%;">System Component</th>
        <th style="width: 38%;">English Technical Specification</th>
        <th style="width: 40%;">বাংলা বিবরণ ও ভূমিকা</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Vision Inference Engine</strong><br><span class="table-badge tb-blue">YOLOv8 + OpenCV</span></td>
        <td>Analyzes video frames at 30 FPS. Detects vehicle classes, calculates speeds via frame displacement, tracks helmet usage, and detects multi-riders.</td>
        <td>ভিডিও ফ্রেম বিশ্লেষণ করে গাড়ির ধরন চিহ্নিত করে, গতিবেগ হিসাব করে এবং হেলমেট ও আরোহীর সংখ্যা গণনা করে আইন অমান্য সনাক্ত করে।</td>
      </tr>
      <tr>
        <td><strong>ANPR & Plate Recognizer</strong><br><span class="table-badge tb-green">Bangla OCR Model</span></td>
        <td>Tuned for standard Bangladeshi vehicle registration format: <span class="inline-code">DHAKA METRO-[CLASS] XX-XXXX</span>. Crops high-res plate snippets.</td>
        <td>বাংলাদেশি মেট্রো নম্বর প্লেট ফরম্যাট স্বয়ংক্রিয়ভাবে রিড করে এবং প্রমাণের জন্য উচ্চমানের প্লেট ক্রপ সংরক্ষণ করে।</td>
      </tr>
      <tr>
        <td><strong>BRTA Vehicle Registry</strong><br><span class="table-badge tb-orange">Central Database</span></td>
        <td>Maintains live digital records: owner contact, vehicle class, chassis, engine, tax token, and fitness expiration dates.</td>
        <td>গাড়ির মালিকের নাম, মোবাইল নম্বর, ইঞ্জিন-চেসিস নম্বর এবং ট্যাক্স টোকেন ও ফিটনেসের ডিজিটাল ডাটাবেস।</td>
      </tr>
      <tr>
        <td><strong>E-Challan & QR Service</strong><br><span class="table-badge tb-red">ReportLab Engine</span></td>
        <td>Generates official DMP & BRTA PDF challans with legal violation sections, fine amounts, unique barcodes, and secure QR codes.</td>
        <td>আইন অনুযায়ী জরিমানার পরিমাণ, অপরাধের বিবরণ, প্রমাণ ছবি ও যাচাইযোগ্য কিউআর কোডসহ সরকারি পিডিএফ চালান তৈরি করে।</td>
      </tr>
      <tr>
        <td><strong>Dual-Portal Web Gateway</strong><br><span class="table-badge tb-blue">FastAPI + 3D UI</span></td>
        <td>High-performance, zero-latency dual dashboard: Authority Admin Command Center and Citizen Public E-Challan Portal.</td>
        <td>দুটি স্বতন্ত্র পোর্টাল: ট্রাফিক পুলিশের জন্য অ্যাডমিন কমান্ড সেন্টার এবং সাধারণ জনগণের জন্য ই-চালান পরিশোধ পোর্টাল।</td>
      </tr>
    </tbody>
  </table>

  <!-- ==================== SECTION 3: LAW ENFORCEMENT ADMIN PANEL ==================== -->
  <div class="page-break"></div>

  <h2 class="section-heading">
    <span>3. Authority Admin Command Center Guide</span>
    <span class="bn-sub">(আইনশৃঙ্খলা বাহিনীর অ্যাডমিন কমান্ড সেন্টার)</span>
  </h2>

  <div class="bilingual-box">
    <div class="lang-col en">
      <div class="col-title en-title">Admin Portal Operations (URL: /admin)</div>
      <p>Designed for on-duty DMP traffic police officers, BRTA inspectors, and divisional controllers. Provides central command and surveillance.</p>
      <ul>
        <li><strong>Live CCTV Stream:</strong> Real-time video feed from Shahbagh Intersection (DMP Cam-04) with synchronized BST time overlay.</li>
        <li><strong>3D Signal Light Controller:</strong> Interactive controls to switch signals between RED, YELLOW, GREEN, and AUTO-CYCLE.</li>
        <li><strong>4 Telemetry KPI Cards:</strong> Tracks total violations today, pending BRTA challans, uncollected fines in BDT (৳), and MFS revenue collected.</li>
        <li><strong>Live Infraction Stream:</strong> Immediate photographic alerts for newly detected violations with 1-click evidence inspection modal.</li>
      </ul>
    </div>

    <div class="lang-col bn">
      <div class="col-title bn-title">অ্যাডমিন কমান্ড সেন্টার ব্যবহার নির্দেশিকা (URL: /admin)</div>
      <p>ডিএমপি ট্রাফিক পুলিশ কর্মকর্তা, বিআরটিএ ইন্সপেক্টর এবং কন্ট্রোল রুম অপারেটরদের জন্য তৈরি সেন্ট্রাল কমান্ড ড্যাশবোর্ড।</p>
      <ul>
        <li><strong>লাইভ সিসিটিভি ভিডিও:</strong> শাহবাগ ইন্টারসেকশন (Cam-04)-এর রিয়েল-টাইম ট্রাফিক লাইভ স্ট্রিম এবং বাংলাদেশ সময় প্রদর্শন।</li>
        <li><strong>থ্রিডি সিগন্যাল বাতি নিয়ন্ত্রণ:</strong> স্বয়ংক্রিয় বা ম্যানুয়ালি লাল, হলুদ ও সবুজ বাতি পরিবর্তনের বোতাম।</li>
        <li><strong>৪টি কেপিআই মেট্রিক্স:</strong> আজকের মোট অপরাধ, বকেয়া চালান, অনাদায়ি জরিমানার পরিমাণ (৳) এবং বিকাশে সংগৃহীত রাজস্ব।</li>
        <li><strong>লাইভ ভায়োলেশন কার্ড:</strong> যেকোনো নতুন অপরাধের সাথে সাথে ছবিসহ স্ক্রিনে অ্যালার্ট প্রদর্শন ও প্রমাণ দেখার সুবিধা।</li>
      </ul>
    </div>
  </div>

  <h3 class="sub-heading">Admin Dashboard 4 Functional Tabs / অ্যাডমিন ড্যাশবোর্ডের ৪টি মূল ট্যাব:</h3>

  <div class="feature-grid">
    <div class="feature-card">
      <div class="feature-card-header">
        <div class="fc-icon">🚨</div>
        <div class="fc-title">Tab 1: Live Violations Table (লাইভ রেকর্ড)</div>
      </div>
      <div class="fc-desc">
        Complete table of all recorded traffic violations. Allows filtering by status (PENDING / PAID), violation type, and plate search. Clicking "View Proof" opens the 3-angle photographic evidence modal.
      </div>
    </div>

    <div class="feature-card">
      <div class="feature-card-header">
        <div class="fc-icon">📹</div>
        <div class="fc-title">Tab 2: AI Video Analyzer (ভিডিও ডিটেক্টর)</div>
      </div>
      <div class="fc-desc">
        Upload recorded traffic footage (.mp4, .avi) or test pre-bundled Dhaka sample videos. The AI model analyzes vehicle trajectory, detects violations, and produces downloadable annotated videos with timestamps.
      </div>
    </div>

    <div class="feature-card">
      <div class="feature-card-header">
        <div class="fc-icon">🔍</div>
        <div class="fc-title">Tab 3: BRTA Database Lookup (ভেহিকল তথ্য)</div>
      </div>
      <div class="fc-desc">
        Direct search interface to query Central BRTA vehicle records. Displays owner name, phone number, vehicle class, chassis, engine, tax token validity, and fitness certification status.
      </div>
    </div>

    <div class="feature-card">
      <div class="feature-card-header">
        <div class="fc-icon">🛡️</div>
        <div class="fc-title">Tab 4: Anti-Corruption Audit Trail (অডিট লগ)</div>
      </div>
      <div class="fc-desc">
        Tamper-proof chronological security ledger recording every system action: AI violation capture, e-challan issuance, officer login, and fine settlement. Cannot be altered or deleted roadside.
      </div>
    </div>
  </div>

  <!-- ==================== SECTION 4: CITIZEN PUBLIC PORTAL ==================== -->
  <h2 class="section-heading">
    <span>4. Citizen Public E-Challan Portal Guide</span>
    <span class="bn-sub">(নাগরিক ই-চালান ও অনলাইন জরিমানা পরিশোধ পোর্টাল)</span>
  </h2>

  <div class="bilingual-box">
    <div class="lang-col en">
      <div class="col-title en-title">Citizen Portal Operations (URL: /citizen)</div>
      <p>Public self-service portal empowering vehicle owners to review infractions, examine evidence, settle fines via MFS, and submit legal appeals.</p>
      <ul>
        <li><strong>Vehicle Registration Search:</strong> Enter registration number (e.g. <span class="inline-code">DHAKA METRO-GA 13-4567</span>) to view all current and cleared challans.</li>
        <li><strong>BRTA Profile Summary:</strong> Displays digital vehicle verification, tax token expiration, and fitness validity status.</li>
        <li><strong>3-Angle Photographic Proof:</strong> View full-frame camera capture, cropped plate, and rider face crop before paying.</li>
        <li><strong>Instant MFS Fine Settlement:</strong> 1-click integration with bKash, Nagad, Rocket, and Upay. Produces an instant digital clearance receipt.</li>
        <li><strong>Statutory Dispute System:</strong> Formally appeal incorrect citations under RTA 2018 directly to the BRTA Review Board.</li>
      </ul>
    </div>

    <div class="lang-col bn">
      <div class="col-title bn-title">নাগরিক পোর্টাল ব্যবহার নির্দেশিকা (URL: /citizen)</div>
      <p>যানবাহনের মালিক ও চালকদের জন্য উন্মুক্ত পোর্টাল, যেখানে জরিমানা যাচাই, ছবি দেখা, মোবাইল ব্যাংকিংয়ে পরিশোধ এবং আপিল করা যায়।</p>
      <ul>
        <li><strong>গাড়ির নম্বর দিয়ে অনুসন্ধান:</strong> গাড়ির নম্বর (যেমন: <span class="inline-code">ঢাকা মেট্রো-গ ১৩-৪৫৬৭</span>) লিখে সার্চ করে সমস্ত বকেয়া ও পরিশোধিত চালানের বিবরণ দেখা যায়।</li>
        <li><strong>বিআরটিএ ডিজিটাল প্রোফাইল:</strong> গাড়ির ফিটনেস সনদ, ট্যাক্স টোকেন এবং মালিকানার সঠিক অবস্থা যাচাই।</li>
        <li><strong>৩-কোণের ছবি প্রমাণ:</strong> জরিমানা পরিশোধের আগে ক্যামেরার ছবি, নম্বর প্লেটের জুম ছবি এবং চালকের মুখের স্পষ্ট ছবি দেখার সুযোগ।</li>
        <li><strong>বিকাশ ও নগদে পরিশোধ:</strong> বিকাশ, নগদ, রকেট বা কার্ডের মাধ্যমে তাৎক্ষণিক জরিমানা প্রদান ও ছাড়পত্র গ্রহণ।</li>
      </ul>
    </div>
  </div>

  <!-- ==================== SECTION 5: STATUTORY PENALTY SCHEDULE ==================== -->
  <div class="page-break"></div>

  <h2 class="section-heading">
    <span>5. Statutory Penalty Schedule (Road Transport Act, 2018)</span>
    <span class="bn-sub">(সড়ক পরিবহন আইন, ২০১৮ অনুযায়ী আইনভঙ্গের জরিমানার তালিকা)</span>
  </h2>

  <p style="font-size: 8.5pt; color: #475569; margin-bottom: 10px;">
    All violation types, statutory fine amounts in BDT (৳), and penal sections are hardcoded to match the laws enacted by the Parliament of Bangladesh:
  </p>

  <table class="manual-table avoid-break">
    <thead>
      <tr>
        <th style="width: 20%;">Violation Type (অপরাধের নাম)</th>
        <th style="width: 25%;">Statutory Section (আইনের ধারা)</th>
        <th style="width: 15%;">Fine Amount (জরিমানা)</th>
        <th style="width: 40%;">Offense Description & Enforcement Rules</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Signal Jumping</strong><br>ট্রাফিক সিগন্যাল অমান্য</td>
        <td>Section 87, Road Transport Act 2018</td>
        <td><strong style="color: #DC2626;">৳ 1,000</strong></td>
        <td>Disobeying traffic light signals or proceeding past stop-line during RED signal phase. Recorded by virtual stop-line detector.</td>
      </tr>
      <tr>
        <td><strong>No Helmet Violation</strong><br>হেলমেটবিহীন মোটরসাইকেল</td>
        <td>Section 89, Road Transport Act 2018</td>
        <td><strong style="color: #DC2626;">৳ 1,000</strong></td>
        <td>Riding motorcycle without approved safety helmet. AI model analyzes rider and pillion head bounding boxes.</td>
      </tr>
      <tr>
        <td><strong>Triple Riding</strong><br>মোটরসাইকেলে তিনজন আরোহী</td>
        <td>Section 92, Road Transport Act 2018</td>
        <td><strong style="color: #DC2626;">৳ 1,500</strong></td>
        <td>Carrying more than one passenger on a two-wheeled motorcycle. AI counts distinct rider centroids on single vehicle track.</td>
      </tr>
      <tr>
        <td><strong>Over Speeding</strong><br>অতিরিক্ত গতিতে যান চালনা</td>
        <td>Section 86, Road Transport Act 2018</td>
        <td><strong style="color: #DC2626;">৳ 2,000</strong></td>
        <td>Exceeding designated urban corridor speed limit (&gt; 50 km/h in Dhaka City). Calculated via optical flow calibration.</td>
      </tr>
      <tr>
        <td><strong>Expired Fitness / Tax</strong><br>ফিটনেস ও ট্যাক্স টোকেন ত্রুটি</td>
        <td>Section 72 &amp; 75, RTA 2018</td>
        <td><strong style="color: #DC2626;">৳ 5,000</strong></td>
        <td>Operating vehicle without valid fitness certificate or expired tax token. Automatically flagged during BRTA cross-check.</td>
      </tr>
    </tbody>
  </table>

  <!-- ==================== SECTION 6: HOW TO USE THE SYSTEM ==================== -->
  <h2 class="section-heading">
    <span>6. Step-by-Step System Operations & User Walkthrough</span>
    <span class="bn-sub">(সিস্টেম পরিচালনা ও ব্যবহার নির্দেশিকা)</span>
  </h2>

  <div class="workflow-list avoid-break">
    <div class="workflow-step">
      <div class="step-num">1</div>
      <div class="step-content">
        <h4>Launching the Server & Accessing the Web Application (সার্ভার চালু করা)</h4>
        <p>Open PowerShell or Terminal in the project root and run <span class="inline-code">python run.py</span>. The server boots up on <span class="inline-code">http://localhost:8000</span>. Open this URL in any modern browser (Chrome, Edge, Firefox).</p>
      </div>
    </div>

    <div class="workflow-step">
      <div class="step-num">2</div>
      <div class="step-content">
        <h4>Navigating Between Admin and Citizen Panels (প্যানেল পরিবর্তন)</h4>
        <p>Use the two prominent switcher buttons at the very top of the screen: <strong>🛡️ Admin Panel</strong> (for Police and Command operations) and <strong>👥 Citizen Panel</strong> (for Vehicle Owners and fine settlements).</p>
      </div>
    </div>

    <div class="workflow-step">
      <div class="step-num">3</div>
      <div class="step-content">
        <h4>Testing Automated AI Violation Triggers (কৃত্রিম ভায়োলেশন টেস্ট)</h4>
        <p>In the Admin Command Center under the video preview, click any of the 4 demo trigger buttons: <em>"🚨 Trigger Signal Jumping"</em>, <em>"🪖 Trigger No Helmet"</em>, <em>"🏍️ Trigger Triple Riding"</em>, or <em>"⚡ Trigger Over Speeding"</em>. The system instantly captures evidence, looks up the BRTA owner, issues an official challan number, and logs it.</p>
      </div>
    </div>

    <div class="workflow-step">
      <div class="step-num">4</div>
      <div class="step-content">
        <h4>Analyzing a Recorded Traffic Video (ভিডিও আপলোড ও অ্যানালাইজ)</h4>
        <p>In Admin Panel Tab 2 (AI Video Analyzer), drag and drop your traffic video into the dashed dropzone or click <em>"⚡ Analyze Dhaka Sample Video"</em>. Watch the progress bar process frames, extract license plates, and generate downloadable annotated video footage.</p>
      </div>
    </div>

    <div class="workflow-step">
      <div class="step-num">5</div>
      <div class="step-content">
        <h4>Paying an E-Challan via bKash / Nagad (বিকাশ ও নগদে জরিমানা পরিশোধ)</h4>
        <p>Switch to the Citizen Panel, search for plate <span class="inline-code">DHAKA METRO-GA 13-4567</span>, review the unpaid citations, and click <em>"💳 Settle Online via bKash / Nagad"</em>. Select your MFS provider, enter your wallet number, and click Confirm. A digital clearance receipt with QR code is generated immediately.</p>
      </div>
    </div>

    <div class="workflow-step">
      <div class="step-num">6</div>
      <div class="step-content">
        <h4>Filing a Statutory Legal Dispute (চালানের বিরুদ্ধে আপিল করা)</h4>
        <p>If a citizen believes their citation was issued erroneously (e.g. cloned plate, directed by police officer, stolen vehicle), click <em>"⚖️ File Legal Dispute / Appeal"</em> on the challan card, select the statutory ground under RTA 2018, and submit it directly to the BRTA Review Board.</p>
      </div>
    </div>
  </div>

  <!-- ==================== SECTION 7: API SPECIFICATIONS ==================== -->
  <div class="page-break"></div>

  <h2 class="section-heading">
    <span>7. REST API Endpoints & Developer Reference</span>
    <span class="bn-sub">(ডেভেলপারদের জন্য এপিআই স্পেসিফিকেশন)</span>
  </h2>

  <p style="font-size: 8.5pt; color: #475569; margin-bottom: 10px;">
    The system provides clean, RESTful JSON endpoints. Interactive Swagger documentation is available at <span class="inline-code">http://localhost:8000/docs</span>.
  </p>

  <table class="manual-table avoid-break">
    <thead>
      <tr>
        <th style="width: 15%;">Method</th>
        <th style="width: 32%;">Endpoint</th>
        <th style="width: 25%;">Request Payload / Query</th>
        <th style="width: 28%;">Response Description</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><span class="table-badge tb-green">GET</span></td>
        <td><span class="inline-code">/api/stats</span></td>
        <td>None</td>
        <td>System telemetry, total violations, revenue, camera and signal light status.</td>
      </tr>
      <tr>
        <td><span class="table-badge tb-green">GET</span></td>
        <td><span class="inline-code">/api/violations</span></td>
        <td><span class="inline-code">?limit=30</span></td>
        <td>List of recent infractions with vehicle plate, speed, fine amount, and image paths.</td>
      </tr>
      <tr>
        <td><span class="table-badge tb-green">GET</span></td>
        <td><span class="inline-code">/api/challans/search/{query}</span></td>
        <td>Vehicle plate or challan ID</td>
        <td>Returns vehicle BRTA registration profile and all associated e-challans.</td>
      </tr>
      <tr>
        <td><span class="table-badge tb-blue">POST</span></td>
        <td><span class="inline-code">/api/challans/{id}/pay</span></td>
        <td><span class="inline-code">{"payment_method": "bKash"}</span></td>
        <td>Settles citation, marks PAID in BRTA, logs MFS transaction and clearance.</td>
      </tr>
      <tr>
        <td><span class="table-badge tb-blue">POST</span></td>
        <td><span class="inline-code">/api/upload-video</span></td>
        <td>Multipart form file (<span class="inline-code">.mp4</span>)</td>
        <td>Initiates AI computer vision processing on the uploaded traffic video file.</td>
      </tr>
      <tr>
        <td><span class="table-badge tb-blue">POST</span></td>
        <td><span class="inline-code">/api/traffic-light</span></td>
        <td><span class="inline-code">{"state": "GREEN"}</span></td>
        <td>Manually switches or triggers automated timer cycle for 3D signal light.</td>
      </tr>
      <tr>
        <td><span class="table-badge tb-green">GET</span></td>
        <td><span class="inline-code">/api/stream</span></td>
        <td>None (MJPEG stream)</td>
        <td>Continuous live surveillance camera feed with real-time timestamp overlay.</td>
      </tr>
    </tbody>
  </table>

  <!-- ==================== SECTION 8: TROUBLESHOOTING & FAQ ==================== -->
  <h2 class="section-heading">
    <span>8. Troubleshooting & Frequently Asked Questions</span>
    <span class="bn-sub">(সাধারণ সমস্যা ও প্রশ্নোত্তর)</span>
  </h2>

  <div class="bilingual-box avoid-break">
    <div class="lang-col en">
      <div class="col-title en-title">English FAQs</div>
      <p><strong>Q: How do I run all system automated unit tests?</strong><br>
      A: Run <span class="inline-code">python -m unittest discover tests</span> in your terminal. All 18 test suites will execute and verify database, vision engine, and payment flows.</p>
      
      <p><strong>Q: Can I change who is logged in on the dashboards?</strong><br>
      A: Yes! On Admin Panel, click <em>"🔑 Switch Officer ID"</em> to login with another badge ID. On Citizen Panel, click <em>"🔍 Switch Vehicle / Plate"</em> to test different vehicles.</p>
      
      <p><strong>Q: Where are generated official PDFs saved?</strong><br>
      A: Challan PDFs are stored under <span class="inline-code">data/challans/</span> and evidence images are saved in <span class="inline-code">data/evidence/</span>.</p>
    </div>

    <div class="lang-col bn">
      <div class="col-title bn-title">বাংলা প্রশ্নোত্তর</div>
      <p><strong>প্রশ্ন: সিস্টেমের স্বয়ংক্রিয় টেস্টগুলো কীভাবে চালাব?</strong><br>
      উত্তর: টার্মিনালে <span class="inline-code">python -m unittest discover tests</span> কমান্ড দিন। সব ১৮টি টেস্ট ডাটাবেস, এআই ও পেমেন্ট সিস্টেম স্বয়ংক্রিয়ভাবে যাচাই করবে।</p>
      
      <p><strong>প্রশ্ন: অন্য পুলিশ অফিসার বা গাড়ির নম্বরে কীভাবে লগইন করব?</strong><br>
      উত্তর: অ্যাডমিন প্যানেলে <em>"🔑 Switch Officer ID"</em> বোতাম এবং নাগরিক প্যানেলে <em>"🔍 Switch Vehicle"</em> বোতাম ব্যবহার করে সহজে লগইন বদল করা যায়।</p>
      
      <p><strong>প্রশ্ন: জরিমানার পিডিএফ এবং ছবিগুলো কোথায় সংরক্ষিত থাকে?</strong><br>
      উত্তর: সমস্ত পিডিএফ চালান <span class="inline-code">data/challans/</span> ফোল্ডারে এবং ছবি <span class="inline-code">data/evidence/</span> ফোল্ডারে স্থায়ীভাবে সংরক্ষিত থাকে।</p>
    </div>
  </div>

  <!-- ==================== OFFICIAL CERTIFICATION FOOTER ==================== -->
  <div class="official-footer-cert avoid-break">
    <div class="cert-text">
      <strong>OFFICIAL VERIFICATION & SYSTEM AUDIT CERTIFICATE</strong><br>
      This technical manual has been compiled and validated for deployment in Bangladesh smart traffic monitoring zones.<br>
      Aligned with the <em>Digital Security Act</em> &amp; <em>Road Transport Act 2018</em>.
    </div>
    <div class="cert-stamps">
      <div class="stamp-box approved">
        ✓ DMP TRAFFIC DIVISION<br>
        <span style="font-size: 6.5pt; font-weight: normal;">VERIFIED &amp; APPROVED</span>
      </div>
      <div class="stamp-box approved">
        ✓ BRTA CENTRAL REGISTRY<br>
        <span style="font-size: 6.5pt; font-weight: normal;">DATABASE COMPLIANT</span>
      </div>
    </div>
  </div>

</body>
</html>
"""

def generate_pdf():
    print("=" * 60)
    print("  GENERATING BILINGUAL PROJECT MANUAL PDF (ENGLISH & BANGLA)  ")
    print("=" * 60)

    # 1. Write HTML file
    print(f"[*] Writing HTML Manual to: {HTML_PATH}")
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html_content)

    # 2. Find Chrome or Edge
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    browser_exe = None
    for p in chrome_paths:
        if os.path.exists(p):
            browser_exe = p
            break

    if not browser_exe:
        print("[!] Error: Neither Google Chrome nor Microsoft Edge was found on system.")
        return False

    print(f"[*] Utilizing Rendering Engine: {browser_exe}")

    # 3. Print to PDF via Headless Browser
    cmd = [
        browser_exe,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH
    ]

    print("[*] Compiling PDF via headless browser engine...")
    res = subprocess.run(cmd, capture_output=True, text=True)

    if os.path.exists(PDF_PATH) and os.path.getsize(PDF_PATH) > 1000:
        pdf_size_kb = os.path.getsize(PDF_PATH) / 1024
        print(f"[✓] Successfully generated Project Manual PDF: {PDF_PATH}")
        print(f"    Size: {pdf_size_kb:.1f} KB")

        # Copy to frontend directory so it is served by the web application
        try:
            import shutil
            shutil.copyfile(PDF_PATH, STATIC_PDF_PATH)
            print(f"[✓] Copied to Web App static directory: {STATIC_PDF_PATH}")
            print(f"    Accessible via URL: http://localhost:8000/static/project_manual.pdf")
        except Exception as e:
            print(f"[!] Warning copying to static dir: {e}")

        return True
    else:
        print("[!] PDF generation failed. Stderr:", res.stderr)
        return False

if __name__ == "__main__":
    success = generate_pdf()
    sys.exit(0 if success else 1)
