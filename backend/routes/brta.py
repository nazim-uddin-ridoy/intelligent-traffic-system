"""BRTA National Vehicle & Electronic Driving License Registry endpoints."""
from fastapi import APIRouter, HTTPException

from backend.dependencies import brta, db

router = APIRouter(prefix="/api/brta", tags=["BRTA Registry"])


@router.get("/lookup/{reg_no}")
async def lookup_brta_vehicle(reg_no: str):
    """Query BRTA National Registry for vehicle ownership & compliance info."""
    veh = brta.lookup_vehicle(reg_no)
    if not veh:
        veh = brta.get_or_register_vehicle(reg_no)
    return veh


@router.get("/license/{query}")
async def get_brta_license(query: str):
    """Query BRTA National Electronic Driving License (DL) Central Registry."""
    dl = brta.lookup_driving_license(query)
    if not dl:
        raise HTTPException(
            status_code=404,
            detail=f"Driving License not found in BRTA Central Registry for query '{query}'",
        )
    return dl


@router.get("/licenses")
async def list_brta_licenses():
    """List all registered smart card driving licenses with status and front/back card links."""
    return db.list_all_licenses()


@router.get("/dl-connectivity")
async def get_dl_connectivity():
    """Real-time network connectivity and cryptographic status to BRTA DL Central Database."""
    return brta.verify_dl_connectivity()
