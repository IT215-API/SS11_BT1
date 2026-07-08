from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.dialects.mysql import TINYINT
from database import Base

class ParkingSlot(Base):
    __tablename__ = "parking_slots"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    slot_code = Column(String(50), unique=True, nullable=False)
    zone_name = Column(String(255), nullable=False)
    max_weight = Column(Integer, nullable=False)
    is_available = Column(TINYINT(1), default=1, nullable=False)

    def __repr__(self):
        return f"<ParkingSlot(id={self.id}, slot_code='{self.slot_code}', zone_name='{self.zone_name}')>"