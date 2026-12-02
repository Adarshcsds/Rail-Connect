from datetime import datetime, date
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
class User(Base):
    __tablename__="users"; id: Mapped[int]=mapped_column(primary_key=True); email: Mapped[str]=mapped_column(String(255),unique=True,index=True); full_name: Mapped[str]=mapped_column(String(120)); password_hash: Mapped[str]=mapped_column(String(255)); is_admin: Mapped[bool]=mapped_column(Boolean,default=False); created_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class Station(Base):
    __tablename__="stations"; id: Mapped[int]=mapped_column(primary_key=True); name: Mapped[str]=mapped_column(String(100)); code: Mapped[str]=mapped_column(String(10),unique=True,index=True); city: Mapped[str]=mapped_column(String(100))
class Train(Base):
    __tablename__="trains"; id: Mapped[int]=mapped_column(primary_key=True); train_number: Mapped[str]=mapped_column(String(10),unique=True,index=True); name: Mapped[str]=mapped_column(String(150)); source_station_id: Mapped[int]=mapped_column(ForeignKey("stations.id")); destination_station_id: Mapped[int]=mapped_column(ForeignKey("stations.id")); departure_time: Mapped[str]=mapped_column(String(5)); arrival_time: Mapped[str]=mapped_column(String(5)); fare: Mapped[float]=mapped_column(Numeric(10,2)); available_seats: Mapped[int]=mapped_column(Integer); is_active: Mapped[bool]=mapped_column(Boolean,default=True)
class Booking(Base):
    __tablename__="bookings"; id: Mapped[int]=mapped_column(primary_key=True); pnr: Mapped[str]=mapped_column(String(12),unique=True,index=True); user_id: Mapped[int]=mapped_column(ForeignKey("users.id")); train_id: Mapped[int]=mapped_column(ForeignKey("trains.id")); journey_date: Mapped[date]=mapped_column(Date); passengers: Mapped[int]=mapped_column(Integer); total_fare: Mapped[float]=mapped_column(Numeric(10,2)); status: Mapped[str]=mapped_column(String(20),default="CONFIRMED"); payment_status: Mapped[str]=mapped_column(String(20),default="PAID"); created_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class RevokedToken(Base):
    __tablename__="revoked_tokens"; id: Mapped[int]=mapped_column(primary_key=True); jti: Mapped[str]=mapped_column(String(64),unique=True,index=True); expires_at: Mapped[datetime]=mapped_column(DateTime)
class PasswordReset(Base):
    __tablename__="password_resets"; id: Mapped[int]=mapped_column(primary_key=True); token_hash: Mapped[str]=mapped_column(String(64),unique=True,index=True); user_id: Mapped[int]=mapped_column(ForeignKey("users.id")); expires_at: Mapped[datetime]=mapped_column(DateTime); used: Mapped[bool]=mapped_column(Boolean,default=False)
