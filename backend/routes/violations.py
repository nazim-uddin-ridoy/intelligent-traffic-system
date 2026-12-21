"""Violations, manual scenario triggers, E-Challans, bKash payments, PDF receipts & disputes."""
from datetime import datetime, timedelta
import os
from typing import Optional
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend.dependencies import brta, challan_gen, db
from backend.schemas.requests import DisputeRequest, PaymentRequest, TriggerViolationRequest

router = APIRouter(prefix="/api", tags=["Violations & E-Challans"])


@router.get("/violations")
async def list_violations(limit: int = 50, type_filter: Optional[str] = None, source_filter: Optional[str] = None):
    """List detected traffic violations with evidence references."""
    vios = db.get_all_violations(limit=limit, source_filter=source_filter)
    if type_filter and type_filter != "ALL":
        vios = [v for v in vios if v["violation_type"].lower() == type_filter.lower()]
    return vios


@router.get("/challans/search/{query}")
async def search_challans(query: str):
    """Search challans by Vehicle Registration Number or Challan ID."""
    clean_q = query.strip().upper()
    challan = db.get_challan_by_number(clean_q)
    if challan:
        return [challan]
    return db.get_challans_by_vehicle(clean_q)


@router.get("/challans/{challan_number}")
async def get_challan(challan_number: str):
    """Retrieve full details of an individual BRTA challan."""
    challan = db.get_challan_by_number(challan_number)
    if not challan:
        raise HTTPException(status_code=404, detail="Challan not found")
    return challan


@router.get("/challans/{challan_number}/download")
@router.get("/challans/{challan_number}/pdf")
async def download_challan_pdf(challan_number: str):
    """Download signed official Bangladesh BRTA E-Challan PDF."""
    challan = db.get_challan_by_number(challan_number)
    if not challan:
        raise HTTPException(status_code=404, detail="Challan not found")

    pdf_path = challan.get("pdf_path")
    if not pdf_path or not os.path.exists(pdf_path):
        veh = brta.get_or_register_vehicle(challan["vehicle_number"])
        pdf_path = challan_gen.generate_pdf(challan, challan, veh)
        challan["pdf_path"] = pdf_path

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"BRTA_Challan_{challan_number}.pdf",
    )


@router.post("/challans/{challan_number}/pay")
async def pay_challan_endpoint(challan_number: str, payment: PaymentRequest):
    """Process online citizen payment via bKash / Nagad / Rocket / Upay."""
    challan = db.get_challan_by_number(challan_number)
    if not challan:
        raise HTTPException(status_code=404, detail="Challan not found")

    if challan["payment_status"] == "PAID":
        return {"success": True, "message": "Challan has already been paid.", "transaction_id": challan["transaction_id"]}

    if payment.transaction_id:
        txn_id = payment.transaction_id
    else:
        mfs_prefix = payment.payment_method.upper().replace(" ", "")
        txn_id = f"{mfs_prefix}-TXN-{uuid.uuid4().hex[:8].upper()}"

    success = db.pay_challan(challan_number, txn_id, payment_method=payment.payment_method)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to record payment transaction")

    updated = db.get_challan_by_number(challan_number)
    veh = brta.get_or_register_vehicle(updated["vehicle_number"])
    challan_gen.generate_pdf(updated, updated, veh)

    return {
        "success": True,
        "message": f"Payment of BDT {challan['fine_amount']:.0f} (৳{challan['fine_amount']:.0f}) confirmed via {payment.payment_method}.",
        "transaction_id": txn_id,
        "payment_method": payment.payment_method,
        "challan_number": challan_number,
        "receipt_url": f"/api/challans/{challan_number}/download",
    }


@router.post("/challans/{challan_number}/dispute")
async def dispute_challan_endpoint(challan_number: str, req: DisputeRequest):
    """File a formal dispute against a BRTA traffic challan."""
    challan = db.get_challan_by_number(challan_number)
    if not challan:
        raise HTTPException(status_code=404, detail="Challan not found")

    dispute_id = f"DISP-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    db.log_audit(
        "CITIZEN",
        "CHALLAN_DISPUTE_FILED",
        f"Dispute {dispute_id} filed for {challan_number} by {req.citizen_name} ({req.citizen_phone}). Reason: {req.reason}. Notes: {req.notes or 'None'}",
    )
    return {
        "success": True,
        "dispute_id": dispute_id,
        "challan_number": challan_number,
        "status": "UNDER_REVIEW",
        "message": f"Your dispute has been logged under reference {dispute_id}. The BRTA & DMP Traffic Review Board will inspect the photographic evidence within 3 working days.",
    }


@router.post("/trigger-violation")
async def trigger_violation_scenario(req: TriggerViolationRequest):
    """Manually injects an instant violation scenario to verify Bangladesh automation pipeline."""
    v_type = req.violation_type
    plate = (req.vehicle_plate or "").strip().upper()

    if v_type in ["No Helmet", "Triple Riding"]:
        if plate and ("GA 13" in plate or "CHA 11" in plate):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid vehicle class: {v_type} violations cannot be issued against non-motorcycles.",
            )
        if not plate:
            plate = "DHAKA METRO-HA 12-3456" if v_type == "No Helmet" else "DHAKA METRO-LA 45-8912"
    elif v_type == "Over Speeding":
        if not plate or "GA 13" in plate:
            plate = "CHATTA METRO-CHA 11-2233"
    elif not plate:
        plate = "DHAKA METRO-GA 13-4567"

    veh = brta.get_or_register_vehicle(plate)
    fine = 1000.0
    sec = "Section 87, Road Transport Act 2018 (Red Light Signal Violation)"

    if v_type == "Over Speeding":
        fine = 2000.0
        sec = f"Section 86, Road Transport Act 2018 (Speed {req.speed or 78.5:.1f} km/h > Limit 50 km/h)"
    elif v_type == "No Helmet":
        fine = 1000.0
        sec = "Section 92(1), Road Transport Act 2018 (Riding Two-Wheeler Without Helmet)"
    elif v_type == "Triple Riding":
        fine = 2000.0
        sec = "Section 88, Road Transport Act 2018 (Overloading Pillion Riders on Motorcycle)"
    elif v_type == "Signal Jumping":
        fine = 1000.0
        sec = "Section 87, Road Transport Act 2018 (Disobeying Traffic Signal / Red Light Violation)"

    from scripts.generate_assets import create_synthetic_evidence_images

    ts_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    vio_id = f"VIO-DMP-{datetime.now().strftime('%Y%m%d%H%M%S')}-TEST"
    challan_no = f"DMP-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
    main_p, plate_p, face_p = create_synthetic_evidence_images(vio_id, plate, v_type)

    vio_data = {
        "violation_id": vio_id,
        "violation_type": v_type,
        "vehicle_number": plate,
        "timestamp": ts_str,
        "location": "Shahbagh Intersection, Dhaka (DMP Cam-04)",
        "speed": req.speed if req.speed else (78.5 if v_type == "Over Speeding" else 42.0),
        "speed_limit": 50.0,
        "evidence_image": main_p,
        "plate_crop": plate_p,
        "face_crop": face_p,
        "status": "CHALLAN_ISSUED",
        "fine_amount": fine,
        "section_violated": sec,
        "video_timestamp_sec": 0.0,
        "source_video": "MANUAL_TRIGGER",
    }
    db.record_violation(vio_data)

    challan_data = {
        "challan_number": challan_no,
        "violation_id": vio_id,
        "vehicle_number": plate,
        "owner_name": veh.get("owner_name", "Citizen of Bangladesh"),
        "fine_amount": fine,
        "issue_date": ts_str,
        "due_date": (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d"),
        "payment_status": "PENDING",
    }
    pdf_p = challan_gen.generate_pdf(challan_data, vio_data, veh)
    challan_data["pdf_path"] = pdf_p
    db.create_challan(challan_data)

    return {
        "success": True,
        "violation_id": vio_id,
        "challan_number": challan_no,
        "violation_type": v_type,
        "fine_amount": fine,
        "currency": "BDT",
        "pdf_path": f"/challan-files/{os.path.basename(pdf_p)}",
    }
