"""
Database Service Layer using SQLModel & SQLAlchemy.
Works identically with Supabase PostgreSQL (`DATABASE_URL`) and local SQLite fallback.
"""
from contextlib import contextmanager
from datetime import datetime
import os
import sqlite3
from typing import Any, Dict, List, Optional

from sqlalchemy import func, inspect, text
from sqlmodel import Session, SQLModel, create_engine, select

from backend.config import DATA_DIR, get_database_url
from database.sql_models import (
    AuditLogRecord,
    ChallanRecord,
    DrivingLicenseRecord,
    RegisteredFaceRecord,
    VehicleRecord,
    VideoTaskRecord,
    ViolationRecord,
)

DB_PATH = os.path.join(DATA_DIR, "traffic_system.db")

ALLOWED_INSPECTOR_TABLES = (
    "vehicles",
    "driving_licenses",
    "registered_faces",
    "violations",
    "challans",
    "video_tasks",
    "audit_logs",
)


def _normalize_plate(value: str) -> str:
    return (value or "").replace("-", "").replace(" ", "").strip().upper()


def _to_dict(obj: SQLModel) -> Dict[str, Any]:
    return obj.model_dump()


class DatabaseService:
    """Repository/data access layer backed by SQLModel (PostgreSQL or SQLite)."""

    def __init__(self, db_path: Optional[str] = None, database_url: Optional[str] = None):
        self.db_path = db_path or DB_PATH
        self.database_url = database_url or get_database_url(db_path)
        self.is_sqlite = self.database_url.startswith("sqlite:")

        connect_args = {"check_same_thread": False} if self.is_sqlite else {}
        pool_kwargs = {} if self.is_sqlite else {"pool_pre_ping": True, "pool_size": 5, "max_overflow": 5}
        self.engine = create_engine(
            self.database_url,
            echo=False,
            connect_args=connect_args,
            **pool_kwargs,
        )
        self.init_db()

    @contextmanager
    def get_session(self):
        """Yield a managed SQLModel Session."""
        with Session(self.engine) as session:
            yield session

    @contextmanager
    def get_connection(self):
        """Backward-compatible SQLite connection helper for local inspection scripts."""
        if not self.is_sqlite:
            raise RuntimeError("Direct sqlite3 connection requested while using PostgreSQL.")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self):
        """Create schema tables across PostgreSQL or SQLite and seed BRTA initial records."""
        SQLModel.metadata.create_all(self.engine)
        self._seed_bangladesh_data()

    def _seed_bangladesh_data(self):
        """Seed authentic Bangladesh BRTA vehicles, faces, and Smart Card driving licenses."""
        with self.get_session() as session:
            vehicle_count = session.exec(select(func.count()).select_from(VehicleRecord)).one()
            if vehicle_count < 5:
                seed_vehicles = [
                    VehicleRecord(
                        reg_number="DHAKA METRO-GA 13-4567",
                        owner_name="Mohammad Rafiqul Islam",
                        owner_phone="+880 1711-234567",
                        owner_email="rafiqul.islam@gmail.com",
                        address="House 42, Road 11, Dhanmondi, Dhaka-1209",
                        vehicle_type="Car",
                        make_model="Toyota Premio F 1.5",
                        chassis_number="BRTA-DHK-CHS-98421",
                        engine_number="1NZ-FE-38912",
                        registration_date="2021-03-15",
                        tax_token_validity="2027-03-14",
                        fitness_validity="2026-08-20",
                        insurance_validity="2027-03-14",
                    ),
                    VehicleRecord(
                        reg_number="DHAKA METRO-HA 12-3456",
                        owner_name="Tanvir Ahmed Shakib",
                        owner_phone="+880 1819-876543",
                        owner_email="tanvir.shakib@yahoo.com",
                        address="Flat 5B, Green Shanta Tower, Mirpur-10, Dhaka",
                        vehicle_type="Motorcycle",
                        make_model="Bajaj Pulsar 150 Dual Disc",
                        chassis_number="BRTA-DHK-CHS-11234",
                        engine_number="PULS-DTS-9921",
                        registration_date="2022-07-20",
                        tax_token_validity="2027-07-19",
                        fitness_validity="2026-11-15",
                        insurance_validity="2027-07-19",
                    ),
                    VehicleRecord(
                        reg_number="DHAKA METRO-LA 45-8912",
                        owner_name="Nusrat Jahan Chowdhury",
                        owner_phone="+880 1912-334455",
                        owner_email="nusrat.jahan@hotmail.com",
                        address="Road 7, Block D, Bashundhara R/A, Dhaka",
                        vehicle_type="Motorcycle",
                        make_model="Yamaha FZS V3 FI ABS",
                        chassis_number="BRTA-DHK-CHS-77621",
                        engine_number="YAM-FI-4412",
                        registration_date="2023-01-10",
                        tax_token_validity="2028-01-09",
                        fitness_validity="2027-01-09",
                        insurance_validity="2028-01-09",
                    ),
                    VehicleRecord(
                        reg_number="CHATTA METRO-CHA 11-2233",
                        owner_name="Syed Farhan Ali",
                        owner_phone="+880 1610-998877",
                        owner_email="farhan.ali@ctg-corp.com",
                        address="24 Agrabad Commercial Area, Chattogram",
                        vehicle_type="Microbus",
                        make_model="Toyota Noah X Hybrid",
                        chassis_number="BRTA-CTG-CHS-55412",
                        engine_number="2ZR-FXE-8831",
                        registration_date="2022-11-05",
                        tax_token_validity="2027-11-04",
                        fitness_validity="2026-12-01",
                        insurance_validity="2027-11-04",
                    ),
                    VehicleRecord(
                        reg_number="DHAKA METRO-KHA 21-9876",
                        owner_name="Kazi Nazmul Huda",
                        owner_phone="+880 1713-445566",
                        owner_email="nazmul.huda@bd-telecom.com",
                        address="House 18, Sector 4, Uttara, Dhaka-1230",
                        vehicle_type="Car",
                        make_model="Honda Civic Turbo",
                        chassis_number="BRTA-DHK-CHS-88124",
                        engine_number="L15B7-5512",
                        registration_date="2023-05-18",
                        tax_token_validity="2028-05-17",
                        fitness_validity="2027-05-17",
                        insurance_validity="2028-05-17",
                    ),
                    VehicleRecord(
                        reg_number="DHAKA METRO-BA 14-1234",
                        owner_name="Haji Abdul Gafur (Ena Paribahan)",
                        owner_phone="+880 1715-667788",
                        owner_email="gafur.ena@transport.com.bd",
                        address="Sayedabad Bus Terminal, Dhaka",
                        vehicle_type="Bus",
                        make_model="Hino 1J Plus AC",
                        chassis_number="BRTA-DHK-CHS-33211",
                        engine_number="J08E-7721",
                        registration_date="2020-02-10",
                        tax_token_validity="2026-02-09",
                        fitness_validity="2026-10-30",
                        insurance_validity="2026-12-31",
                    ),
                    VehicleRecord(
                        reg_number="SYLHET METRO-HA 15-6789",
                        owner_name="Mahbubur Rahman",
                        owner_phone="+880 1720-112233",
                        owner_email="mahbub.syl@gmail.com",
                        address="Zindabazar, Sylhet Sadar, Sylhet",
                        vehicle_type="Motorcycle",
                        make_model="TVS Apache RTR 160 4V",
                        chassis_number="BRTA-SYL-CHS-90123",
                        engine_number="RTR-4V-1102",
                        registration_date="2022-09-12",
                        tax_token_validity="2027-09-11",
                        fitness_validity="2026-09-11",
                        insurance_validity="2027-09-11",
                    ),
                    VehicleRecord(
                        reg_number="DHAKA METRO-THA 11-5544",
                        owner_name="Subrata Paul",
                        owner_phone="+880 1817-556677",
                        owner_email="subrata.paul@gmail.com",
                        address="Kamlapur Station Road, Motijheel, Dhaka",
                        vehicle_type="CNG Auto-rickshaw",
                        make_model="Bajaj RE 4-Stroke CNG",
                        chassis_number="BRTA-DHK-CHS-44331",
                        engine_number="RE-CNG-8891",
                        registration_date="2021-08-14",
                        tax_token_validity="2026-08-13",
                        fitness_validity="2026-11-20",
                        insurance_validity="2026-08-13",
                    ),
                ]
                for v in seed_vehicles:
                    session.merge(v)

                seed_faces = [
                    RegisteredFaceRecord(person_id="PERS-BD-001", name="Mohammad Rafiqul Islam", license_number="DK0123456L", reg_number="DHAKA METRO-GA 13-4567", nid_number="NID: 19852691234500012"),
                    RegisteredFaceRecord(person_id="PERS-BD-002", name="Tanvir Ahmed Shakib", license_number="DK0882194M", reg_number="DHAKA METRO-HA 12-3456", nid_number="NID: 19962698765400034"),
                    RegisteredFaceRecord(person_id="PERS-BD-003", name="Nusrat Jahan Chowdhury", license_number="DK0458912P", reg_number="DHAKA METRO-LA 45-8912", nid_number="NID: 19982691122300056"),
                    RegisteredFaceRecord(person_id="PERS-BD-004", name="Syed Farhan Ali", license_number="CT0112233M", reg_number="CHATTA METRO-CHA 11-2233", nid_number="NID: 19892695544100078"),
                ]
                for f in seed_faces:
                    session.merge(f)
                session.commit()

            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            dl_count = session.exec(select(func.count()).select_from(DrivingLicenseRecord)).one()
            if dl_count < 4:
                seed_licenses = [
                    DrivingLicenseRecord(
                        license_number="DK0123456L", nid_number="19852691234500012",
                        driver_name="Mohammad Rafiqul Islam", driver_bangla_name="মোহাম্মদ রফিকুল ইসলাম",
                        father_or_husband="Late Abdul Mannan Islam", mother_name="Rahima Begum",
                        date_of_birth="1985-06-14", blood_group="B+ (+ve)",
                        issue_date="2018-04-10", expiry_date="2028-04-09",
                        issuing_circle="BRTA Dhaka Metro Circle-1 (Mirpur)",
                        license_type="NON-PROFESSIONAL", vehicle_classes="LIGHT, MOTORCYCLE",
                        status="ACTIVE / VALID", demerit_points=2, max_demerit_points=12,
                        chip_uid="BD-EMV-9941-8821", linked_vehicle_reg="DHAKA METRO-GA 13-4567",
                        address="House 42, Road 11, Dhanmondi, Dhaka-1209", emergency_phone="+880 1711-234567",
                        card_front_url="/static/assets/licenses/license_dk0123456l_front.png",
                        card_back_url="/static/assets/licenses/license_dk0123456l_back.png",
                        biometric_afis_status="VERIFIED (10-FINGERPRINT AFIS MATCH 99.4%)",
                        last_sync_timestamp=now_str,
                    ),
                    DrivingLicenseRecord(
                        license_number="DK0882194M", nid_number="19962698765400034",
                        driver_name="Tanvir Ahmed Shakib", driver_bangla_name="তানভীর আহমেদ সাকিব",
                        father_or_husband="Md. Shakil Ahmed", mother_name="Nasrin Sultana",
                        date_of_birth="1996-07-20", blood_group="O+ (+ve)",
                        issue_date="2021-08-15", expiry_date="2031-08-14",
                        issuing_circle="BRTA Dhaka Metro Circle-2 (Ekuria)",
                        license_type="NON-PROFESSIONAL", vehicle_classes="MOTORCYCLE ONLY",
                        status="ACTIVE / VALID", demerit_points=1, max_demerit_points=12,
                        chip_uid="BD-EMV-8823-1109", linked_vehicle_reg="DHAKA METRO-HA 12-3456",
                        address="Flat 5B, Green Shanta Tower, Mirpur-10, Dhaka", emergency_phone="+880 1819-876543",
                        card_front_url="/static/assets/licenses/license_dk0882194m_front.png",
                        card_back_url="/static/assets/licenses/license_dk0882194m_back.png",
                        biometric_afis_status="VERIFIED (10-FINGERPRINT AFIS MATCH 98.9%)",
                        last_sync_timestamp=now_str,
                    ),
                    DrivingLicenseRecord(
                        license_number="DK0458912P", nid_number="19982691122300056",
                        driver_name="Nusrat Jahan Chowdhury", driver_bangla_name="নুসরাত জাহান চৌধুরী",
                        father_or_husband="Dr. A. K. Chowdhury", mother_name="Farhana Chowdhury",
                        date_of_birth="1998-01-10", blood_group="A+ (+ve)",
                        issue_date="2022-02-05", expiry_date="2032-02-04",
                        issuing_circle="BRTA Dhaka Metro Circle-1 (Uttara)",
                        license_type="NON-PROFESSIONAL", vehicle_classes="MOTORCYCLE, LIGHT",
                        status="ACTIVE / VALID", demerit_points=2, max_demerit_points=12,
                        chip_uid="BD-EMV-4412-7789", linked_vehicle_reg="DHAKA METRO-LA 45-8912",
                        address="Road 7, Block D, Bashundhara R/A, Dhaka", emergency_phone="+880 1912-334455",
                        card_front_url="/static/assets/licenses/license_dk0458912p_front.png",
                        card_back_url="/static/assets/licenses/license_dk0458912p_back.png",
                        biometric_afis_status="VERIFIED (10-FINGERPRINT AFIS MATCH 99.1%)",
                        last_sync_timestamp=now_str,
                    ),
                    DrivingLicenseRecord(
                        license_number="CT0112233M", nid_number="19892695544100078",
                        driver_name="Syed Farhan Ali", driver_bangla_name="সৈয়দ ফারহান আলী",
                        father_or_husband="Syed Mokbul Ali", mother_name="Fatema Khatun",
                        date_of_birth="1989-05-11", blood_group="AB+ (+ve)",
                        issue_date="2019-11-12", expiry_date="2029-11-11",
                        issuing_circle="BRTA Chattogram Metro Circle (Hathazari)",
                        license_type="PROFESSIONAL", vehicle_classes="LIGHT, MEDIUM, PSV",
                        status="ACTIVE / VALID", demerit_points=2, max_demerit_points=12,
                        chip_uid="BD-EMV-5541-2290", linked_vehicle_reg="CHATTA METRO-CHA 11-2233",
                        address="24 Agrabad Commercial Area, Chattogram", emergency_phone="+880 1610-998877",
                        card_front_url="/static/assets/licenses/license_ct0112233m_front.png",
                        card_back_url="/static/assets/licenses/license_ct0112233m_back.png",
                        biometric_afis_status="VERIFIED (10-FINGERPRINT AFIS MATCH 98.7%)",
                        last_sync_timestamp=now_str,
                    ),
                ]
                for dl in seed_licenses:
                    session.merge(dl)
                session.commit()
                self.log_audit("SYSTEM_INIT", "DATABASE_SEED_BD", "Seeded Bangladesh BRTA Smart Card Driving License registry")

            # Featured showcase vehicles & licenses (Toyota Allion GA 31-9957 + TVS Apache LA 55-2877)
            featured_vehicles = [
                VehicleRecord(
                    reg_number="DHAKA METRO-GA 31-9957",
                    owner_name="Mohammad Tanvir Hossain",
                    owner_phone="+880 1712-319957",
                    owner_email="tanvir.hossain@uttara-motors.com.bd",
                    address="House 18, Road 4, Sector 7, Uttara, Dhaka-1230",
                    vehicle_type="Car",
                    make_model="Toyota Allion A15 (Silver Metallic)",
                    chassis_number="BRTA-DHK-NZT260-319957",
                    engine_number="1NZ-FE-995731",
                    registration_date="2019-02-14",
                    tax_token_validity="2028-02-13",
                    fitness_validity="2027-02-13",
                    insurance_validity="2028-02-13",
                ),
                VehicleRecord(
                    reg_number="DHAKA METRO-LA 55-2877",
                    owner_name="Md. Ridoy Hasan",
                    owner_phone="+880 1755-552877",
                    owner_email="ridoy.hasan@brta-citizen.bd",
                    address="House 24, Road 6, Mirpur-11, Dhaka-1216",
                    vehicle_type="Motorcycle",
                    make_model="TVS Apache RTR 160 4V (Matte Black)",
                    chassis_number="BRTA-DHK-TVS-552877",
                    engine_number="APACHE-4V-552877",
                    registration_date="2023-05-10",
                    tax_token_validity="2028-05-09",
                    fitness_validity="2027-05-09",
                    insurance_validity="2028-05-09",
                ),
            ]
            for fv in featured_vehicles:
                if not session.get(VehicleRecord, fv.reg_number):
                    session.add(fv)

            featured_faces = [
                RegisteredFaceRecord(person_id="PERS-BD-005", name="Mohammad Tanvir Hossain", license_number="DK0319957L", reg_number="DHAKA METRO-GA 31-9957", nid_number="NID: 19882691319957001"),
                RegisteredFaceRecord(person_id="PERS-BD-006", name="Md. Ridoy Hasan", license_number="DK0552877M", reg_number="DHAKA METRO-LA 55-2877", nid_number="NID: 20012691552877004"),
            ]
            for ff in featured_faces:
                if not session.get(RegisteredFaceRecord, ff.person_id):
                    session.add(ff)

            featured_licenses = [
                DrivingLicenseRecord(
                    license_number="DK0319957L", nid_number="19882691319957001",
                    driver_name="Mohammad Tanvir Hossain", driver_bangla_name="মোহাম্মদ তানভীর হোসেন",
                    father_or_husband="Md. Alamgir Hossain", mother_name="Suraiya Begum",
                    date_of_birth="1988-03-18", blood_group="B+ (+ve)",
                    issue_date="2019-02-14", expiry_date="2029-02-13",
                    issuing_circle="BRTA Dhaka Metro Circle-1 (Mirpur)",
                    license_type="NON-PROFESSIONAL", vehicle_classes="LIGHT, MOTORCYCLE",
                    status="ACTIVE / VALID", demerit_points=1, max_demerit_points=12,
                    chip_uid="BD-EMV-3199-5701", linked_vehicle_reg="DHAKA METRO-GA 31-9957",
                    address="House 18, Road 4, Sector 7, Uttara, Dhaka-1230", emergency_phone="+880 1712-319957",
                    card_front_url="/static/assets/licenses/license_dk0319957l_front.png",
                    card_back_url="/static/assets/licenses/license_dk0319957l_back.png",
                    biometric_afis_status="VERIFIED (10-FINGERPRINT AFIS MATCH 99.6%)",
                    last_sync_timestamp=now_str,
                ),
                DrivingLicenseRecord(
                    license_number="DK0552877M", nid_number="20012691552877004",
                    driver_name="Md. Ridoy Hasan", driver_bangla_name="মোঃ হৃদয় হাসান",
                    father_or_husband="Md. Abul Kashem Hasan", mother_name="Rokeya Begum",
                    date_of_birth="2001-08-12", blood_group="O+ (+ve)",
                    issue_date="2023-05-10", expiry_date="2033-05-09",
                    issuing_circle="BRTA Dhaka Metro Circle-2 (Ekuria)",
                    license_type="NON-PROFESSIONAL", vehicle_classes="MOTORCYCLE ONLY",
                    status="ACTIVE / VALID", demerit_points=1, max_demerit_points=12,
                    chip_uid="BD-EMV-5528-7704", linked_vehicle_reg="DHAKA METRO-LA 55-2877",
                    address="House 24, Road 6, Mirpur-11, Dhaka-1216", emergency_phone="+880 1755-552877",
                    card_front_url="/static/assets/licenses/license_dk0552877m_front.png",
                    card_back_url="/static/assets/licenses/license_dk0552877m_back.png",
                    biometric_afis_status="VERIFIED (10-FINGERPRINT AFIS MATCH 99.5%)",
                    last_sync_timestamp=now_str,
                ),
            ]
            for fl in featured_licenses:
                if not session.get(DrivingLicenseRecord, fl.license_number):
                    session.add(fl)
            session.commit()

    def log_audit(self, actor: str, action: str, details: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_session() as session:
            session.add(AuditLogRecord(timestamp=timestamp, actor=actor, action=action, details=details))
            session.commit()

    def get_vehicle_by_plate(self, plate_number: str) -> Optional[Dict[str, Any]]:
        clean_plate = _normalize_plate(plate_number)
        with self.get_session() as session:
            stmt = select(VehicleRecord).where(
                func.upper(func.replace(func.replace(VehicleRecord.reg_number, "-", ""), " ", "")) == clean_plate
            )
            row = session.exec(stmt).first()
            return _to_dict(row) if row else None

    def register_or_get_vehicle(self, reg_number: str) -> Dict[str, Any]:
        existing = self.get_vehicle_by_plate(reg_number)
        if existing:
            return existing

        clean_reg = reg_number.strip().upper()
        formatted_reg = clean_reg if ("METRO" in clean_reg or "MET" in clean_reg) else f"DHAKA METRO-{clean_reg}"
        new_veh = VehicleRecord(
            reg_number=formatted_reg,
            owner_name=f"Citizen of Bangladesh ({formatted_reg[-7:]})",
            owner_phone="+880 1700-000000",
            owner_email=f"owner.{formatted_reg.replace(' ', '').lower()}@traffic.gov.bd",
            address="Tejgaon Industrial Area, Dhaka-1208",
            vehicle_type="Motorcycle" if ("HA" in formatted_reg or "LA" in formatted_reg) else "Car",
            make_model="Standard Motor Vehicle",
            chassis_number=f"BRTA-DHK-CHS-{formatted_reg[-4:]}",
            engine_number=f"ENG-{formatted_reg[-4:]}",
            registration_date="2022-01-01",
            tax_token_validity="2027-01-01",
            fitness_validity="2026-12-31",
            insurance_validity="2027-01-01",
        )
        with self.get_session() as session:
            session.merge(new_veh)
            session.commit()
        return self.get_vehicle_by_plate(formatted_reg)

    def record_violation(self, violation: Dict[str, Any]) -> str:
        # Ensure parent FK vehicle exists in PostgreSQL/SQLite before inserting violation
        self.register_or_get_vehicle(violation["vehicle_number"])

        rec = ViolationRecord(
            violation_id=violation["violation_id"],
            violation_type=violation["violation_type"],
            vehicle_number=violation["vehicle_number"],
            timestamp=violation["timestamp"],
            location=violation.get("location", "Shahbagh Intersection, Dhaka (DMP Cam-04)"),
            speed=float(violation.get("speed", 0.0) or 0.0),
            speed_limit=float(violation.get("speed_limit", 50.0) or 50.0),
            evidence_image=violation.get("evidence_image", ""),
            plate_crop=violation.get("plate_crop", ""),
            face_crop=violation.get("face_crop", ""),
            status=violation.get("status", "CHALLAN_ISSUED"),
            fine_amount=float(violation.get("fine_amount", 1000.0) or 1000.0),
            section_violated=violation.get("section_violated", "Section 87, Road Transport Act 2018"),
            video_timestamp_sec=float(violation.get("video_timestamp_sec", 0.0) or 0.0),
            source_video=violation.get("source_video", "LIVE_CCTV"),
        )
        with self.get_session() as session:
            session.merge(rec)
            session.commit()
        self.log_audit(
            "AI_VISION_DETECTOR",
            "VIOLATION_DETECTED",
            f"Recorded {violation['violation_type']} for {violation['vehicle_number']} (Fine: BDT {violation.get('fine_amount', 1000.0)})",
        )
        return violation["violation_id"]

    def create_challan(self, challan: Dict[str, Any]) -> str:
        rec = ChallanRecord(
            challan_number=challan["challan_number"],
            violation_id=challan["violation_id"],
            vehicle_number=challan["vehicle_number"],
            owner_name=challan["owner_name"],
            fine_amount=float(challan["fine_amount"]),
            issue_date=challan["issue_date"],
            due_date=challan["due_date"],
            payment_status=challan.get("payment_status", "PENDING"),
            payment_method=challan.get("payment_method"),
            payment_date=challan.get("payment_date"),
            transaction_id=challan.get("transaction_id"),
            pdf_path=challan.get("pdf_path", ""),
        )
        with self.get_session() as session:
            session.merge(rec)
            session.commit()
        self.log_audit(
            "DMP_AUTOMATION",
            "BRTA_CHALLAN_ISSUED",
            f"Issued BRTA Challan {challan['challan_number']} to {challan['owner_name']} (BDT {challan['fine_amount']})",
        )
        return challan["challan_number"]

    def get_all_violations(self, limit: int = 50, source_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.get_session() as session:
            stmt = (
                select(ViolationRecord, ChallanRecord, VehicleRecord)
                .outerjoin(ChallanRecord, ViolationRecord.violation_id == ChallanRecord.violation_id)
                .outerjoin(VehicleRecord, ViolationRecord.vehicle_number == VehicleRecord.reg_number)
            )
            if source_filter:
                stmt = stmt.where(ViolationRecord.source_video == source_filter)
            stmt = stmt.order_by(ViolationRecord.timestamp.desc()).limit(limit)

            results = []
            for vio, ch, veh in session.exec(stmt).all():
                item = _to_dict(vio)
                item["challan_number"] = ch.challan_number if ch else None
                item["payment_status"] = ch.payment_status if ch else None
                item["payment_method"] = ch.payment_method if ch else None
                item["pdf_path"] = ch.pdf_path if ch else None
                item["owner_name"] = veh.owner_name if veh else None
                item["make_model"] = veh.make_model if veh else None
                results.append(item)
            return results

    def get_challan_by_number(self, challan_number: str) -> Optional[Dict[str, Any]]:
        with self.get_session() as session:
            stmt = (
                select(ChallanRecord, ViolationRecord, VehicleRecord)
                .join(ViolationRecord, ChallanRecord.violation_id == ViolationRecord.violation_id)
                .outerjoin(VehicleRecord, ChallanRecord.vehicle_number == VehicleRecord.reg_number)
                .where(func.upper(ChallanRecord.challan_number) == challan_number.strip().upper())
            )
            row = session.exec(stmt).first()
            if not row:
                return None
            ch, vio, veh = row
            out = _to_dict(ch)
            out.update({
                "violation_type": vio.violation_type,
                "location": vio.location,
                "timestamp": vio.timestamp,
                "speed": vio.speed,
                "speed_limit": vio.speed_limit,
                "evidence_image": vio.evidence_image,
                "plate_crop": vio.plate_crop,
                "face_crop": vio.face_crop,
                "section_violated": vio.section_violated,
                "video_timestamp_sec": vio.video_timestamp_sec,
                "owner_phone": veh.owner_phone if veh else None,
                "owner_email": veh.owner_email if veh else None,
                "address": veh.address if veh else None,
                "make_model": veh.make_model if veh else None,
                "chassis_number": veh.chassis_number if veh else None,
            })
            return out

    def get_challans_by_vehicle(self, vehicle_number: str) -> List[Dict[str, Any]]:
        clean_reg = _normalize_plate(vehicle_number)
        with self.get_session() as session:
            stmt = (
                select(ChallanRecord, ViolationRecord, VehicleRecord)
                .join(ViolationRecord, ChallanRecord.violation_id == ViolationRecord.violation_id)
                .outerjoin(VehicleRecord, ChallanRecord.vehicle_number == VehicleRecord.reg_number)
                .where(
                    func.upper(func.replace(func.replace(ChallanRecord.vehicle_number, "-", ""), " ", "")).contains(
                        clean_reg
                    )
                )
                .order_by(ChallanRecord.issue_date.desc())
            )
            results = []
            for ch, vio, veh in session.exec(stmt).all():
                out = _to_dict(ch)
                out.update({
                    "violation_type": vio.violation_type,
                    "location": vio.location,
                    "timestamp": vio.timestamp,
                    "speed": vio.speed,
                    "speed_limit": vio.speed_limit,
                    "evidence_image": vio.evidence_image,
                    "plate_crop": vio.plate_crop,
                    "face_crop": vio.face_crop,
                    "section_violated": vio.section_violated,
                    "video_timestamp_sec": vio.video_timestamp_sec,
                    "owner_phone": veh.owner_phone if veh else None,
                    "owner_email": veh.owner_email if veh else None,
                    "address": veh.address if veh else None,
                    "make_model": veh.make_model if veh else None,
                })
                results.append(out)
            return results

    def pay_challan(self, challan_number: str, transaction_id: str, payment_method: str = "bKash") -> bool:
        pay_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_session() as session:
            ch = session.get(ChallanRecord, challan_number)
            if not ch:
                return False
            ch.payment_status = "PAID"
            ch.payment_method = payment_method
            ch.payment_date = pay_time
            ch.transaction_id = transaction_id
            session.add(ch)
            session.commit()
        self.log_audit(
            "MFS_GATEWAY",
            "CHALLAN_PAID_BDT",
            f"Challan {challan_number} marked PAID via {payment_method}. Txn: {transaction_id}",
        )
        return True

    def save_video_task(self, task_id: str, filename: str, status: str = "PROCESSING", total_frames: int = 0):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rec = VideoTaskRecord(
            task_id=task_id,
            video_filename=filename,
            upload_time=now,
            status=status,
            total_frames=total_frames,
            progress=0,
        )
        with self.get_session() as session:
            session.merge(rec)
            session.commit()

    def update_video_task(
        self,
        task_id: str,
        progress: int,
        processed_frames: int,
        violations_count: int,
        status: str = "PROCESSING",
        annotated_video_path: str = "",
    ):
        with self.get_session() as session:
            task = session.get(VideoTaskRecord, task_id)
            if not task:
                return
            task.progress = progress
            task.processed_frames = processed_frames
            task.violations_count = violations_count
            task.status = status
            task.annotated_video_path = annotated_video_path
            session.add(task)
            session.commit()

    def get_video_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        with self.get_session() as session:
            task = session.get(VideoTaskRecord, task_id)
            return _to_dict(task) if task else None

    def get_dashboard_stats(self) -> Dict[str, Any]:
        with self.get_session() as session:
            total_violations = session.exec(select(func.count()).select_from(ViolationRecord)).one()
            pending_challans = session.exec(
                select(func.count()).select_from(ChallanRecord).where(ChallanRecord.payment_status == "PENDING")
            ).one()
            paid_challans = session.exec(
                select(func.count()).select_from(ChallanRecord).where(ChallanRecord.payment_status == "PAID")
            ).one()
            total_revenue = session.exec(
                select(func.coalesce(func.sum(ChallanRecord.fine_amount), 0.0)).where(
                    ChallanRecord.payment_status == "PAID"
                )
            ).one()
            unpaid_revenue = session.exec(
                select(func.coalesce(func.sum(ChallanRecord.fine_amount), 0.0)).where(
                    ChallanRecord.payment_status == "PENDING"
                )
            ).one()

            by_type_rows = session.exec(
                select(ViolationRecord.violation_type, func.count()).group_by(ViolationRecord.violation_type)
            ).all()
            by_type = {vt: int(cnt) for vt, cnt in by_type_rows}

            recent_logs = [
                _to_dict(r)
                for r in session.exec(
                    select(AuditLogRecord).order_by(AuditLogRecord.log_id.desc()).limit(10)
                ).all()
            ]

            return {
                "total_violations": int(total_violations or 0),
                "pending_challans": int(pending_challans or 0),
                "paid_challans": int(paid_challans or 0),
                "total_revenue": float(total_revenue or 0.0),
                "unpaid_revenue": float(unpaid_revenue or 0.0),
                "currency": "BDT (৳)",
                "violations_by_type": by_type,
                "recent_audit_logs": recent_logs,
            }

    def inspect_tables(self, table: Optional[str] = None, limit: int = 12) -> Dict[str, Any]:
        """Engine-agnostic table schema & latest-rows inspector (PostgreSQL + SQLite)."""
        safe_limit = max(1, min(int(limit), 50))
        selected = table if table in ALLOWED_INSPECTOR_TABLES else "violations"
        inspector = inspect(self.engine)

        tables_summary = []
        selected_schema = []
        selected_rows: List[Dict[str, Any]] = []

        with self.get_session() as session:
            for tbl in ALLOWED_INSPECTOR_TABLES:
                cnt = int(session.exec(text(f"SELECT COUNT(*) FROM {tbl}")).scalar_one())
                pk_cols = set(inspector.get_pk_constraint(tbl).get("constrained_columns") or [])
                cols = [
                    {
                        "name": c["name"],
                        "type": str(c["type"]),
                        "pk": c["name"] in pk_cols,
                    }
                    for c in inspector.get_columns(tbl)
                ]
                tables_summary.append({
                    "name": tbl,
                    "row_count": cnt,
                    "column_count": len(cols),
                    "columns": cols,
                })
                if tbl == selected:
                    selected_schema = cols

            # Order deterministically across PostgreSQL and SQLite
            pk_list = inspector.get_pk_constraint(selected).get("constrained_columns") or []
            order_col = pk_list[0] if pk_list else (selected_schema[0]["name"] if selected_schema else "1")
            result = session.exec(text(f"SELECT * FROM {selected} ORDER BY {order_col} DESC LIMIT :lim").bindparams(lim=safe_limit))
            for row in result.mappings():
                rec: Dict[str, Any] = {}
                for k, val in row.items():
                    if isinstance(val, str) and len(val) > 140:
                        val = val[:137] + "..."
                    rec[k] = val
                selected_rows.append(rec)

        db_size_kb = (
            round(os.path.getsize(self.db_path) / 1024.0, 1)
            if (self.is_sqlite and os.path.exists(self.db_path))
            else 0.0
        )
        return {
            "database_engine": "SQLite 3" if self.is_sqlite else "PostgreSQL (Supabase)",
            "database_file": "data/traffic_system.db" if self.is_sqlite else "Supabase Cloud PostgreSQL",
            "database_size_kb": db_size_kb,
            "selected_table": selected,
            "tables": tables_summary,
            "schema": selected_schema,
            "rows": selected_rows,
        }

    # ================= BRTA ELECTRONIC DRIVING LICENSE METHODS =================
    def get_driving_license(self, license_number: str) -> Optional[Dict[str, Any]]:
        clean_no = _normalize_plate(license_number)
        with self.get_session() as session:
            stmt = select(DrivingLicenseRecord).where(
                func.upper(func.replace(func.replace(DrivingLicenseRecord.license_number, "-", ""), " ", "")) == clean_no
            )
            row = session.exec(stmt).first()
            return _to_dict(row) if row else None

    def get_license_by_vehicle(self, reg_number: str) -> Optional[Dict[str, Any]]:
        clean_reg = _normalize_plate(reg_number)
        with self.get_session() as session:
            stmt = select(DrivingLicenseRecord).where(
                func.upper(func.replace(func.replace(DrivingLicenseRecord.linked_vehicle_reg, "-", ""), " ", "")) == clean_reg
            )
            row = session.exec(stmt).first()
            return _to_dict(row) if row else None

    def get_license_by_any(self, query: str) -> Optional[Dict[str, Any]]:
        clean_q = _normalize_plate(query)
        with self.get_session() as session:
            stmt = select(DrivingLicenseRecord).where(
                (func.upper(func.replace(func.replace(DrivingLicenseRecord.license_number, "-", ""), " ", "")) == clean_q)
                | (func.upper(func.replace(func.replace(DrivingLicenseRecord.linked_vehicle_reg, "-", ""), " ", "")) == clean_q)
                | (func.upper(func.replace(func.replace(DrivingLicenseRecord.nid_number, "-", ""), " ", "")) == clean_q)
                | (func.upper(DrivingLicenseRecord.driver_name).contains(query.strip().upper()))
            )
            row = session.exec(stmt).first()
            return _to_dict(row) if row else None

    def list_all_licenses(self) -> List[Dict[str, Any]]:
        with self.get_session() as session:
            rows = session.exec(select(DrivingLicenseRecord).order_by(DrivingLicenseRecord.driver_name.asc())).all()
            return [_to_dict(r) for r in rows]

    def update_license_demerit_points(self, license_number: str, points: int) -> bool:
        with self.get_session() as session:
            dl = session.get(DrivingLicenseRecord, license_number)
            if not dl:
                return False
            updated_pts = min(dl.max_demerit_points, dl.demerit_points + points)
            dl.demerit_points = updated_pts
            if updated_pts >= 12:
                dl.status = "SUSPENDED (12 DEMERIT POINTS REACHED)"
            elif updated_pts >= 8:
                dl.status = "WARNING (PROBATIONARY AUDIT)"
            session.add(dl)
            session.commit()
            return True
