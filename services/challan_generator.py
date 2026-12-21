"""
Automated E-Challan PDF Generator for Bangladesh Traffic Enforcement.
Aligned with Bangladesh Road Transport Authority (BRTA), Dhaka Metropolitan Police (DMP),
and the Road Transport Act, 2018 (সড়ক পরিবহন আইন, ২০১৮).
"""
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.barcode import qr

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "challans")

class ChallanGenerator:
    def __init__(self, output_dir: str = OUTPUT_DIR):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_pdf(self, challan_data: dict, violation_data: dict, vehicle_data: dict) -> str:
        """
        Generates official Bangladesh BRTA / DMP E-Challan PDF document.
        """
        challan_no = challan_data["challan_number"]
        filename = f"{challan_no}.pdf"
        file_path = os.path.join(self.output_dir, filename)

        doc = SimpleDocTemplate(
            file_path,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=32,
            bottomMargin=32
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'BDChallanTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=15,
            leading=18,
            alignment=1, # Center
            textColor=colors.HexColor('#064E3B') # Forest green of BD emblem
        )
        subtitle_style = ParagraphStyle(
            'BDChallanSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=13,
            alignment=1,
            textColor=colors.HexColor('#1E293B')
        )
        bangla_sub_style = ParagraphStyle(
            'BDBanglaSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=11,
            alignment=1,
            textColor=colors.HexColor('#475569')
        )
        section_hdr = ParagraphStyle(
            'BDSectionHdr',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=10.5,
            leading=14,
            textColor=colors.HexColor('#0F172A')
        )
        normal_style = ParagraphStyle(
            'BDChallanBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor('#1E293B')
        )
        bold_style = ParagraphStyle(
            'BDChallanBold',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor('#0F172A')
        )
        alert_style = ParagraphStyle(
            'BDChallanAlert',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=13,
            textColor=colors.HexColor('#DC2626')
        )

        elements = []

        # 1. Header: Government of Bangladesh & DMP / BRTA
        elements.append(Paragraph("GOVERNMENT OF THE PEOPLE'S REPUBLIC OF BANGLADESH", subtitle_style))
        elements.append(Paragraph("DHAKA METROPOLITAN POLICE - TRAFFIC DIVISION", title_style))
        elements.append(Paragraph("BANGLADESH ROAD TRANSPORT AUTHORITY (BRTA)", subtitle_style))
        elements.append(Paragraph("ELECTRONIC TRAFFIC VIOLATION NOTICE (ROAD TRANSPORT ACT, 2018)", bangla_sub_style))
        elements.append(Spacer(1, 6))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#059669'), spaceBefore=2, spaceAfter=8))

        # 2. Key Notice Identification Box & MFS Payment QR Code
        qr_widget = qr.QrCodeWidget(f"https://epay.traffic.dmp.gov.bd/pay?challan={challan_no}")
        qr_widget.barWidth = 65
        qr_widget.barHeight = 65
        qr_widget.qrVersion = 2
        d_qr = Drawing(65, 65)
        d_qr.add(qr_widget)

        pay_status = challan_data.get("payment_status", "PENDING")
        status_color = "#16A34A" if pay_status == "PAID" else "#DC2626"
        pay_info = f"<font color='{status_color}'><b>{pay_status}</b></font>"
        if pay_status == "PAID" and challan_data.get("transaction_id"):
            pay_info += f" (Via {challan_data.get('payment_method', 'bKash')} - Txn: {challan_data.get('transaction_id')})"

        challan_summary = [
            [Paragraph(f"<b>Challan Number:</b> {challan_no}", normal_style), d_qr],
            [Paragraph(f"<b>Issue Date & Time:</b> {challan_data.get('issue_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}", normal_style), ""],
            [Paragraph(f"<b>Payment Due Date:</b> {challan_data.get('due_date', 'Within 15 Days')}", normal_style), ""],
            [Paragraph(f"<b>Enforcement Authority:</b> DMP Traffic North/South Division", normal_style), ""],
            [Paragraph(f"<b>Payment Status:</b> {pay_info}", normal_style), ""],
        ]
        t_summary = Table(challan_summary, colWidths=[385, 155])
        t_summary.setStyle(TableStyle([
            ('SPAN', (1, 0), (1, 4)),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F0FDF4')),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#86EFAC')),
            ('INNERGRID', (0, 0), (0, -1), 0.5, colors.HexColor('#DCFCE7')),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(t_summary)
        elements.append(Spacer(1, 10))

        # 3. BRTA National Registry Record
        elements.append(Paragraph("1. REGISTERED MOTOR VEHICLE & OWNER INFORMATION (BRTA RECORD)", section_hdr))
        owner_data = [
            [Paragraph("<b>Vehicle Registration No:</b>", bold_style), Paragraph(str(vehicle_data.get("reg_number", violation_data.get("vehicle_number", "N/A"))), bold_style),
             Paragraph("<b>Vehicle Class:</b>", bold_style), Paragraph(str(vehicle_data.get("vehicle_type", "Four Wheeler")), normal_style)],
            [Paragraph("<b>Registered Owner:</b>", bold_style), Paragraph(str(vehicle_data.get("owner_name", "Citizen of Bangladesh")), normal_style),
             Paragraph("<b>Make / Model:</b>", bold_style), Paragraph(str(vehicle_data.get("make_model", "Standard Vehicle")), normal_style)],
            [Paragraph("<b>Contact Phone:</b>", bold_style), Paragraph(str(vehicle_data.get("owner_phone", "+880 1700-000000")), normal_style),
             Paragraph("<b>Registered Email:</b>", bold_style), Paragraph(str(vehicle_data.get("owner_email", "owner@traffic.gov.bd")), normal_style)],
            [Paragraph("<b>Chassis / Engine:</b>", bold_style), Paragraph(f"{vehicle_data.get('chassis_number', 'BRTA-DHK-9921')} / {vehicle_data.get('engine_number', 'ENG-1102')}", normal_style),
             Paragraph("<b>Tax Token / Fitness:</b>", bold_style), Paragraph(f"Valid Till {vehicle_data.get('tax_token_validity', '2027-01-01')}", normal_style)],
            [Paragraph("<b>Owner Address:</b>", bold_style), Paragraph(str(vehicle_data.get("address", "Dhaka Metropolitan Area")), normal_style),
             Paragraph("<b>Insurance Status:</b>", bold_style), Paragraph(str(vehicle_data.get("insurance_validity", "Active")), normal_style)],
        ]
        t_owner = Table(owner_data, colWidths=[130, 140, 120, 150])
        t_owner.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FFFFFF')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(t_owner)
        elements.append(Spacer(1, 10))

        # 4. Violation Details & Fine in BDT
        elements.append(Paragraph("2. TRAFFIC INFRACTION & FINE DETAILS (ROAD TRANSPORT ACT, 2018)", section_hdr))
        vio_type = violation_data.get("violation_type", "Traffic Violation")
        sec = violation_data.get("section_violated", "Section 87, Road Transport Act 2018")
        amt = f"BDT {challan_data.get('fine_amount', 1000.0):,.2f} (৳{challan_data.get('fine_amount', 1000.0):,.0f})"

        src_video = violation_data.get("source_video", "LIVE_CCTV")
        video_sec = violation_data.get("video_timestamp_sec", 0.0)
        video_tag = f" [AI Video Analysis at {video_sec:.1f}s]" if src_video != "LIVE_CCTV" and video_sec > 0 else ""

        violation_table = [
            [Paragraph("<b>Infraction Detected:</b>", bold_style), Paragraph(f"<b>{vio_type}</b>{video_tag}", alert_style)],
            [Paragraph("<b>Legal Section Violated:</b>", bold_style), Paragraph(sec, normal_style)],
            [Paragraph("<b>Location of Occurrence:</b>", bold_style), Paragraph(str(violation_data.get("location", "Shahbagh Intersection, Dhaka (DMP Cam-04)")), normal_style)],
            [Paragraph("<b>Timestamp of Infraction:</b>", bold_style), Paragraph(str(violation_data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))), normal_style)],
            [Paragraph("<b>Detected Speed:</b>", bold_style), Paragraph(f"{violation_data.get('speed', 0.0):.1f} km/h (Prescribed Urban Limit: {violation_data.get('speed_limit', 50.0):.1f} km/h)", normal_style)],
            [Paragraph("<b>Compounding Fine Amount:</b>", bold_style), Paragraph(f"<b>{amt}</b>", alert_style)],
        ]
        t_vio = Table(violation_table, colWidths=[150, 390])
        t_vio.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F8FAFC')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(t_vio)
        elements.append(Spacer(1, 10))

        # 5. Photographic Evidence (Full Scene + ANPR Crop + Rider Face Crop)
        elements.append(Paragraph("3. PHOTOGRAPHIC EVIDENCE (AUTOMATED AI COMPUTER VISION CAPTURE)", section_hdr))

        def make_image_cell(img_path, default_label, w=150, h=95):
            if img_path and os.path.exists(img_path):
                try:
                    return RLImage(img_path, width=w, height=h)
                except Exception:
                    pass
            d = Drawing(w, h)
            d.add(Rect(0, 0, w, h, fillColor=colors.HexColor('#F1F5F9'), strokeColor=colors.HexColor('#CBD5E1')))
            d.add(String(w//2, h//2, default_label, textAnchor='middle', fontName='Helvetica-Bold', fontSize=8.5, fillColor=colors.HexColor('#64748B')))
            return d

        img_main = make_image_cell(violation_data.get("evidence_image"), "Full Scene Snapshot", 250, 105)
        img_plate = make_image_cell(violation_data.get("plate_crop"), "Bangladesh ANPR Plate", 130, 45)
        img_face = make_image_cell(violation_data.get("face_crop"), "Rider / Driver Face", 130, 45)

        plate_face_table = Table([
            [img_plate],
            [Paragraph("<b>ANPR Plate Crop</b>", subtitle_style)],
            [img_face],
            [Paragraph("<b>Rider Face Detection</b>", subtitle_style)]
        ], colWidths=[140])
        plate_face_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
            ('TOPPADDING', (0, 0), (-1, -1), 1),
        ]))

        evidence_table = Table([[img_main, plate_face_table]], colWidths=[290, 250])
        evidence_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#CBD5E1')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(evidence_table)
        elements.append(Spacer(1, 8))

        # 6. Payment Instructions (bKash, Nagad, Rocket)
        elements.append(Paragraph("4. PAYMENT PROCEDURES & MFS GATEWAY (bKash / Nagad / Rocket)", section_hdr))
        terms_text = (
            "1. This is a computer-generated electronic challan issued under the Road Transport Act, 2018.<br/>"
            "2. Penalty may be paid online immediately via <b>bKash (বিকাশ)</b>, <b>Nagad (নগদ)</b>, <b>Rocket (রকেট)</b>, or <b>Upay</b> by scanning the QR code above.<br/>"
            "3. If fine is not paid within 15 days, vehicle fitness and tax token will be automatically suspended in the BRTA central system.<br/>"
            "4. For dispute representation, visit DMP Traffic Helpdesk: <u>https://dmp.gov.bd/traffic-challan</u> with Challan No."
        )
        elements.append(Paragraph(terms_text, normal_style))
        elements.append(Spacer(1, 8))

        # 7. Official DMP Seal & Officer Signature
        footer_data = [
            [Paragraph("<b>Electronic Verification:</b> Verified by DMP AI Traffic Enforcement Cell", normal_style),
             Paragraph("<b>Deputy Commissioner of Police</b><br/>Traffic Division, Dhaka Metropolitan Police", ParagraphStyle('Sign', parent=normal_style, alignment=2))]
        ]
        t_foot = Table(footer_data, colWidths=[330, 210])
        t_foot.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (-1, -1), 1, colors.HexColor('#059669')),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(t_foot)

        doc.build(elements)
        return file_path
