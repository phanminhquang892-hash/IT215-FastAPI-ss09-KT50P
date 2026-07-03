from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from datetime import datetime
app = FastAPI()

flights_db = [
    {
        "id": 1,
        "flight_number": "VN-213",
        "destination": "Da Nang",
        "available_seats": 45,
        "status": "scheduled"
    },
    {
        "id": 2,
        "flight_number": "VJ-122",
        "destination": "Phu Quoc",
        "available_seats": 12,
        "status": "scheduled"
    }
]
class FlightCreate(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)

def response_data(statusCode, message, data, error, path):
    return {
        "statusCode": statusCode,
        "message": message,
        "data": data,
        "error": error,
        "path": path
    }

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail
    )

@app.get("/flights")
async def get_flights(request: Request, status: str | None = None):
    if status is None:
        result = flights_db
    else:
        result = []
        for flight in flights_db:
            if flight["status"] == status:
                result.append(flight)
    return response_data(
        200,
        "Lấy danh sách chuyến bay thành công!",
        result,
        None,
        request.url.path
    )

@app.post("/flights", status_code=201)
async def create_flight(flight: FlightCreate, request: Request):
    for item in flights_db:
        if item["flight_number"] == flight.flight_number:
            raise HTTPException(
                status_code=400,
                detail=response_data(
                    400,
                    "Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                    None,
                    "ERR-AIR-01: Số hiệu chuyến bay đã tồn tại",
                    request.url.path
                )
            )

    new_id = 1
    if len(flights_db) > 0:
        new_id = flights_db[-1]["id"] + 1
    new_flight = {
        "id": new_id,
        "flight_number": flight.flight_number,
        "destination": flight.destination,
        "available_seats": flight.available_seats,
        "status": "scheduled",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    flights_db.append(new_flight)

    data_response = {
        "id": new_flight["id"],
        "flight_number": new_flight["flight_number"],
        "destination": new_flight["destination"],
        "available_seats": new_flight["available_seats"],
        "status": new_flight["status"]
    }
    return response_data(
        201,
        "Khởi tạo chuyến bay mới thành công!",
        data_response,
        None,
        request.url.path
    )

@app.delete("/flights/{flight_id}")
async def delete_flight(flight_id: int, request: Request):
    for flight in flights_db:
        if flight["id"] == flight_id:
            flights_db.remove(flight)
            return response_data(
                200,
                "Hủy chuyến bay thành công!",
                None,
                None,
                request.url.path
            )
    raise HTTPException(
        status_code=404,
        detail=response_data(
            404,
            "Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!",
            None,
            "ERR-AIR-02: Không tìm thấy chuyến bay",
            request.url.path
        )
    )