"""
Database models and schemas for Bangladesh Intelligent Traffic Violation System.
Aligned with Bangladesh Road Transport Authority (BRTA) & Road Transport Act, 2018.
"""
from dataclasses import dataclass
from typing import Optional

@dataclass
class BRTAVehicle:
    reg_number: str            # e.g. "DHAKA METRO-GA 13-4567"
    owner_name: str            # e.g. "Mohammad Rafiqul Islam"
    owner_phone: str           # e.g. "+880 1711-234567"
    owner_email: str           # e.g. "rafiqul.islam@example.com"
    address: str               # e.g. "House 42, Road 11, Dhanmondi, Dhaka"
    vehicle_type: str          # Car, Motorcycle, Microbus, CNG Auto-rickshaw, Bus, Truck
    make_model: str            # e.g. "Toyota Premio 1.5", "Bajaj Pulsar 150", "Honda CB Trigger"
    chassis_number: str
    engine_number: str
    registration_date: str
    tax_token_validity: str
    fitness_validity: str
    insurance_validity: str

@dataclass
class Violation:
    violation_id: str
    violation_type: str        # Signal Jumping, No Helmet, Triple Riding, Over Speeding
    vehicle_number: str
    timestamp: str
    location: str              # e.g. "Shahbagh Intersection, Dhaka"
    speed: float = 0.0
    speed_limit: float = 50.0
    evidence_image: str = ""
    plate_crop: str = ""
    face_crop: str = ""
    status: str = "CHALLAN_ISSUED"
    fine_amount: float = 1000.0 # in BDT ৳
    section_violated: str = "Section 87, Road Transport Act 2018"
    video_timestamp_sec: Optional[float] = None
    source_video: Optional[str] = "LIVE_CCTV"

@dataclass
class Challan:
    challan_number: str        # e.g. "DMP-2026-88124"
    violation_id: str
    vehicle_number: str
    owner_name: str
    fine_amount: float         # in BDT ৳
    issue_date: str
    due_date: str
    payment_status: str = "PENDING"  # PENDING, PAID, DISPUTED
    payment_method: Optional[str] = None # bKash, Nagad, Rocket, Upay
    payment_date: Optional[str] = None
    transaction_id: Optional[str] = None
    pdf_path: str = ""

@dataclass
class AuditLog:
    log_id: int
    timestamp: str
    actor: str
    action: str
    details: str
