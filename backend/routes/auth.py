"""Authentication controller routes (Authority Admin & Citizen Portal)."""
import uuid
from fastapi import APIRouter, HTTPException

from backend.dependencies import brta, db
from backend.schemas.requests import AdminLoginRequest, CitizenLoginRequest

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/admin-login")
async def admin_login(req: AdminLoginRequest):
    """Authenticate police officer or BRTA administrator."""
    clean_id = req.officer_id.strip().upper()
    if clean_id:
        officer_name = "SI K. Rahman" if "5582" in clean_id or clean_id == "ADMIN" else f"Officer {clean_id}"
        badge_no = clean_id if clean_id.startswith("DMP") else f"DMP #{clean_id}"
        db.log_audit(
            "AUTH",
            "ADMIN_LOGIN_SUCCESS",
            f"Officer {officer_name} ({badge_no}) signed into Command Center from {req.station}",
        )
        return {
            "success": True,
            "role": "ADMIN",
            "token": f"TOKEN-ADMIN-{uuid.uuid4().hex[:12]}",
            "user": {
                "officer_id": clean_id,
                "name": officer_name,
                "badge": badge_no,
                "station": req.station or "Shahbagh Traffic Division (DMP)",
                "authority": "Dhaka Metropolitan Police & BRTA",
            },
        }
    raise HTTPException(status_code=401, detail="Invalid Officer ID or Passcode.")


@router.post("/citizen-login")
async def citizen_login(req: CitizenLoginRequest):
    """Authenticate citizen / vehicle owner using phone, NID, or vehicle plate."""
    ident = req.phone_or_nid.strip()
    plate = (req.vehicle_plate or "DHAKA METRO-GA 13-4567").strip().upper()

    veh = brta.lookup_vehicle(plate) or brta.get_or_register_vehicle(plate)
    citizen_name = veh.get("owner_name", "Mohammad Rafiqul Islam")

    db.log_audit(
        "AUTH",
        "CITIZEN_LOGIN_SUCCESS",
        f"Citizen {citizen_name} ({ident}) accessed E-Challan portal for vehicle {plate}",
    )
    return {
        "success": True,
        "role": "CITIZEN",
        "token": f"TOKEN-CITIZEN-{uuid.uuid4().hex[:12]}",
        "user": {
            "name": citizen_name,
            "phone": ident if ident.startswith("01") else veh.get("owner_phone", "01711234567"),
            "nid": ident if len(ident) > 9 and not ident.startswith("01") else "19852692019283471",
            "vehicle_number": plate,
            "vehicle_class": veh.get("vehicle_class", "Motor Car"),
            "address": veh.get("address", "Dhanmondi, Dhaka"),
        },
    }


@router.post("/logout")
async def logout():
    """Logout current session."""
    return {"success": True, "message": "Session terminated."}
