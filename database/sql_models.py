"""
SQLModel ORM tables for Bangladesh Intelligent Traffic Violation & E-Challan System.
Supports both Supabase PostgreSQL (`DATABASE_URL`) and local SQLite transparently.
"""
from typing import Optional
from sqlmodel import Field, SQLModel


class VehicleRecord(SQLModel, table=True):
    __tablename__ = "vehicles"

    reg_number: str = Field(primary_key=True)
    owner_name: str
    owner_phone: str
    owner_email: str
    address: str
    vehicle_type: str
    make_model: str
    chassis_number: str = Field(default="")
    engine_number: str = Field(default="")
    registration_date: str
    tax_token_validity: str
    fitness_validity: str
    insurance_validity: str


class ViolationRecord(SQLModel, table=True):
    __tablename__ = "violations"

    violation_id: str = Field(primary_key=True)
    violation_type: str
    vehicle_number: str = Field(foreign_key="vehicles.reg_number", index=True)
    timestamp: str
    location: str
    speed: float = Field(default=0.0)
    speed_limit: float = Field(default=50.0)
    evidence_image: str = Field(default="")
    plate_crop: str = Field(default="")
    face_crop: str = Field(default="")
    status: str = Field(default="CHALLAN_ISSUED")
    fine_amount: float = Field(default=1000.0)
    section_violated: str = Field(default="")
    video_timestamp_sec: float = Field(default=0.0)
    source_video: str = Field(default="LIVE_CCTV")


class ChallanRecord(SQLModel, table=True):
    __tablename__ = "challans"

    challan_number: str = Field(primary_key=True)
    violation_id: str = Field(foreign_key="violations.violation_id", index=True)
    vehicle_number: str = Field(foreign_key="vehicles.reg_number", index=True)
    owner_name: str
    fine_amount: float
    issue_date: str
    due_date: str
    payment_status: str = Field(default="PENDING")
    payment_method: Optional[str] = Field(default=None)
    payment_date: Optional[str] = Field(default=None)
    transaction_id: Optional[str] = Field(default=None)
    pdf_path: str = Field(default="")


class RegisteredFaceRecord(SQLModel, table=True):
    __tablename__ = "registered_faces"

    person_id: str = Field(primary_key=True)
    name: str
    license_number: str
    reg_number: Optional[str] = Field(default=None)
    nid_number: Optional[str] = Field(default=None)


class DrivingLicenseRecord(SQLModel, table=True):
    __tablename__ = "driving_licenses"

    license_number: str = Field(primary_key=True)
    nid_number: str
    driver_name: str
    driver_bangla_name: str
    father_or_husband: str
    mother_name: str = Field(default="")
    date_of_birth: str
    blood_group: str
    issue_date: str
    expiry_date: str
    issuing_circle: str
    license_type: str
    vehicle_classes: str
    status: str = Field(default="ACTIVE / VALID")
    demerit_points: int = Field(default=0)
    max_demerit_points: int = Field(default=12)
    chip_uid: str
    linked_vehicle_reg: str = Field(index=True)
    address: str
    emergency_phone: str
    card_front_url: str
    card_back_url: str
    biometric_afis_status: str = Field(default="VERIFIED (10-FINGERPRINT AFIS)")
    last_sync_timestamp: str


class VideoTaskRecord(SQLModel, table=True):
    __tablename__ = "video_tasks"

    task_id: str = Field(primary_key=True)
    video_filename: str
    upload_time: str
    status: str = Field(default="PROCESSING")
    progress: int = Field(default=0)
    total_frames: int = Field(default=0)
    processed_frames: int = Field(default=0)
    violations_count: int = Field(default=0)
    annotated_video_path: str = Field(default="")


class AuditLogRecord(SQLModel, table=True):
    __tablename__ = "audit_logs"

    log_id: Optional[int] = Field(default=None, primary_key=True)
    timestamp: str
    actor: str
    action: str
    details: str
