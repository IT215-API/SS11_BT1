from fastapi import FastAPI, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database import SessionLocal, engine, Base, get_db
from models import ParkingSlot
from schemas import ParkingSlotCreate, ParkingSlotResponse
from utils import create_standard_response

# Tạo tất cả các bảng nếu chúng chưa tồn tại
# Điều này nên được chạy một lần khi ứng dụng khởi động hoặc trong một script migrate
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Quản lý Vị trí Xe Công nghệ tại Bãi đỗ",
    description="API để quản lý thông tin các vị trí đỗ xe (Parking Slots) trong một bãi đỗ xe."
)

@app.post("/parking-slots", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)
async def create_parking_slot(request: Request, slot: ParkingSlotCreate, db: Session = Depends(get_db)):
    path = request.url.path
    db_slot = ParkingSlot(**slot.model_dump())
    
    try:
        db.add(db_slot)
        db.commit()
        db.refresh(db_slot)
        return create_standard_response(
            status_code=status.HTTP_201_CREATED,
            message="Thêm vị trí đỗ xe thành công",
            path=path,
            data=ParkingSlotResponse.model_validate(db_slot) # Sử dụng model_validate cho Pydantic v2
        )
    except IntegrityError as e:
        db.rollback()
        if "Duplicate entry" in str(e) and "slot_code" in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Mã vị trí đỗ xe đã tồn tại. Vui lòng chọn mã khác."
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi cơ sở dữ liệu: {e}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Đã xảy ra lỗi không xác định: {e}"
        )

@app.get("/parking-slots", response_model=StandardResponse)
async def read_parking_slots(request: Request, db: Session = Depends(get_db)):
    path = request.url.path
    slots = db.query(ParkingSlot).all()
    return create_standard_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách vị trí đỗ xe thành công",
        path=path,
        data=[ParkingSlotResponse.model_validate(slot) for slot in slots]
    )

@app.get("/parking-slots/{slot_id}", response_model=StandardResponse)
async def read_parking_slot(request: Request, slot_id: int, db: Session = Depends(get_db)):
    path = request.url.path
    db_slot = db.query(ParkingSlot).filter(ParkingSlot.id == slot_id).first()
    if db_slot is None:
        # Yêu cầu đề bài: ngắt tiến trình và trả lỗi 404 nếu không tìm thấy
        return create_standard_response(
            status_code=status.HTTP_404_NOT_FOUND,
            message="Parking slot not found",
            error="Not Found",
            path=path,
            data=None
        )
    return create_standard_response(
        status_code=status.HTTP_200_OK,
        message="Lấy chi tiết vị trí đỗ xe thành công",
        path=path,
        data=ParkingSlotResponse.model_validate(db_slot)
    )