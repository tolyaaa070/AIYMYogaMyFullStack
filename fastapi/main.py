
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, text
from fastapi import Request
from pydantic import BaseModel
from datetime import datetime
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = create_engine("postgresql+psycopg2://postgres:admin@localhost:5432/yoga_db")

@app.get("/api/instructors/")
def get_instructors():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM instructors ORDER BY id"))
        return [dict(row._mapping) for row in result]

@app.get("/api/classes/")
def get_classes():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT c.*, i.name as instructor_name FROM classes c LEFT JOIN instructors i ON c.instructor_id = i.id"))
        return [dict(row._mapping) for row in result]

app.mount("/", StaticFiles(directory="../", html=True), name="static")

class BookingCreate(BaseModel):
    name: str
    phone: str
    instructor: str | None = None
    style: str | None = None
    datetime_text: str | None = None
    format: str = "offline"

@app.post("/api/booking/")
async def create_booking(booking: BookingCreate):
    try:
        with engine.connect() as conn:
            conn.execute(
                text("""
                INSERT INTO bookings 
                (name, phone, instructor, style, datetime_text, format, created_at) 
                VALUES (:name, :phone, :instructor, :style, :datetime_text, :format, :created_at)
                """),
                {
                    "name": booking.name,
                    "phone": booking.phone,
                    "instructor": booking.instructor,
                    "style": booking.style,
                    "datetime_text": booking.datetime_text,
                    "format": booking.format,
                    "created_at": datetime.now()
                }
            )
            conn.commit()
        return {"success": True, "message": "Заявка принята!"}
    except Exception as e:
        return {"success": False, "error": str(e)}
print("http://127.0.0.1:8000")