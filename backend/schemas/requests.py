"""
Pydantic Request DTOs for Bangladesh Intelligent Traffic System API.
"""
from typing import Optional
from pydantic import BaseModel


class PaymentRequest(BaseModel):
    payment_method: str = "bKash"  # bKash, Nagad, Rocket, Upay, Sonali Bank, Card
    payer_name: str = "Mohammad Rafiqul Islam"
    card_or_vpa: Optional[str] = "01711234567"
    transaction_id: Optional[str] = None
    pin_or_otp: Optional[str] = None


class LightControlRequest(BaseModel):
    state: str  # RED, YELLOW, GREEN
    auto_cycle: Optional[bool] = False


class TriggerViolationRequest(BaseModel):
    violation_type: str  # Signal Jumping, No Helmet, Triple Riding, Over Speeding
    vehicle_plate: Optional[str] = "DHAKA METRO-GA 13-4567"
    vehicle_type: Optional[str] = "Car"
    speed: Optional[float] = 78.5


class DisputeRequest(BaseModel):
    reason: str
    citizen_name: Optional[str] = "Citizen of Bangladesh"
    citizen_phone: Optional[str] = "01711234567"
    notes: Optional[str] = ""


class AdminLoginRequest(BaseModel):
    officer_id: str
    password: str
    station: Optional[str] = "Shahbagh Traffic Division (DMP)"


class CitizenLoginRequest(BaseModel):
    phone_or_nid: str
    vehicle_plate: Optional[str] = "DHAKA METRO-GA 13-4567"


class RealDemoDetectionRequest(BaseModel):
    vehicle_plate: Optional[str] = "DHAKA METRO-GA 13-4567"
    violation_type: Optional[str] = "Signal Jumping"
    source: Optional[str] = "Shahbagh Intersection, Dhaka (DMP Cam-04)"
    speed: Optional[float] = 46.5
    video_clip: Optional[str] = None
