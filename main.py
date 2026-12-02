"""RailConnect — a fictional railway booking API."""
from datetime import date, datetime, timedelta, timezone
import hashlib, os, secrets, uuid
import bcrypt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import Booking, PasswordReset, RevokedToken, Station, Train, User

app=FastAPI(title="RailConnect API",version="2.0.0",description="Fictional railway booking platform")
security=HTTPBearer(); SECRET_KEY=os.getenv("SECRET_KEY","change-this-development-secret"); ALGORITHM="HS256"
def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()
def hp(p): return bcrypt.hashpw(p.encode(),bcrypt.gensalt()).decode()
def vp(p,h): return bcrypt.checkpw(p.encode(),h.encode())
def token(u):
    now=datetime.now(timezone.utc); return jwt.encode({"sub":str(u.id),"jti":uuid.uuid4().hex,"exp":now+timedelta(minutes=60)},SECRET_KEY,algorithm=ALGORITHM)
def user(c:HTTPAuthorizationCredentials=Depends(security),db:Session=Depends(get_db)):
    try: p=jwt.decode(c.credentials,SECRET_KEY,algorithms=[ALGORITHM])
    except JWTError: raise HTTPException(401,"Invalid or expired token")
    if db.scalar(select(RevokedToken).where(RevokedToken.jti==p.get("jti"))): raise HTTPException(401,"Token has been logged out")
    u=db.get(User,int(p.get("sub",0)))
    if not u: raise HTTPException(401,"User not found")
    return u
def admin(u:User=Depends(user)):
    if not u.is_admin: raise HTTPException(403,"Administrator access required")
    return u
class Signup(BaseModel): full_name:str=Field(min_length=2); email:EmailStr; password:str=Field(min_length=8,max_length=72)
class Login(BaseModel): email:EmailStr; password:str
class ResetRequest(BaseModel): email:EmailStr
class Reset(BaseModel): token:str; new_password:str=Field(min_length=8,max_length=72)
class StationIn(BaseModel): name:str; code:str=Field(min_length=2,max_length=10); city:str
class TrainIn(BaseModel):
    train_number:str; name:str; source_code:str; destination_code:str; departure_time:str=Field(pattern=r"^\d{2}:\d{2}$"); arrival_time:str=Field(pattern=r"^\d{2}:\d{2}$"); fare:float=Field(gt=0); available_seats:int=Field(ge=0)
class TrainPatch(BaseModel): name:str|None=None; departure_time:str|None=Field(None,pattern=r"^\d{2}:\d{2}$"); arrival_time:str|None=Field(None,pattern=r"^\d{2}:\d{2}$"); fare:float|None=Field(None,gt=0); available_seats:int|None=Field(None,ge=0); is_active:bool|None=None
class BookIn(BaseModel): train_number:str; journey_date:date; passengers:int=Field(ge=1,le=6)
@app.on_event("startup")
def start():
    Base.metadata.create_all(engine)
    with SessionLocal() as d:
        if not d.scalar(select(User).where(User.email=="admin@railconnect.example")):
            d.add(User(email="admin@railconnect.example",full_name="RailConnect Admin",password_hash=hp("AdminPass123"),is_admin=True));d.commit()
@app.get("/")
def home(): return {"message":"Welcome to RailConnect","docs":"/docs"}
@app.post("/auth/signup",status_code=201)
def signup(x:Signup,d:Session=Depends(get_db)):
    if d.scalar(select(User).where(User.email==x.email.lower())): raise HTTPException(409,"Email is already registered")
    u=User(email=x.email.lower(),full_name=x.full_name,password_hash=hp(x.password));d.add(u);d.commit();d.refresh(u);return {"id":u.id,"email":u.email,"message":"Account created"}
@app.post("/auth/login")
def login(x:Login,d:Session=Depends(get_db)):
    u=d.scalar(select(User).where(User.email==x.email.lower()))
    if not u or not vp(x.password,u.password_hash): raise HTTPException(401,"Incorrect email or password")
    return {"access_token":token(u),"token_type":"bearer"}
@app.post("/auth/logout")
def logout(c:HTTPAuthorizationCredentials=Depends(security),u:User=Depends(user),d:Session=Depends(get_db)):
    p=jwt.decode(c.credentials,SECRET_KEY,algorithms=[ALGORITHM]);d.add(RevokedToken(jti=p["jti"],expires_at=datetime.fromtimestamp(p["exp"],timezone.utc)));d.commit();return {"message":"Logged out"}
@app.post("/auth/forgot-password")
def forgot(x:ResetRequest,d:Session=Depends(get_db)):
    u=d.scalar(select(User).where(User.email==x.email.lower()));out={"message":"If the account exists, reset instructions were sent."}
    if u:
        raw=secrets.token_urlsafe(32);d.add(PasswordReset(token_hash=hashlib.sha256(raw.encode()).hexdigest(),user_id=u.id,expires_at=datetime.utcnow()+timedelta(minutes=15)));d.commit()
        if os.getenv("ENVIRONMENT","development")=="development":out["development_reset_token"]=raw
    return out
@app.post("/auth/reset-password")
def reset(x:Reset,d:Session=Depends(get_db)):
    r=d.scalar(select(PasswordReset).where(PasswordReset.token_hash==hashlib.sha256(x.token.encode()).hexdigest(),PasswordReset.used==False))
    if not r or r.expires_at<datetime.utcnow():raise HTTPException(400,"Reset token is invalid or expired")
    d.get(User,r.user_id).password_hash=hp(x.new_password);r.used=True;d.commit();return {"message":"Password reset successfully"}
@app.get("/me")
def me(u:User=Depends(user)):return {"id":u.id,"email":u.email,"full_name":u.full_name,"is_admin":u.is_admin}
@app.post("/admin/stations",status_code=201)
def add_station(x:StationIn,_:User=Depends(admin),d:Session=Depends(get_db)):
    code=x.code.upper()
    if d.scalar(select(Station).where(Station.code==code)):raise HTTPException(409,"Station code already exists")
    s=Station(name=x.name,code=code,city=x.city);d.add(s);d.commit();return {"id":s.id,"code":s.code}
@app.post("/admin/trains",status_code=201)
def add_train(x:TrainIn,_:User=Depends(admin),d:Session=Depends(get_db)):
    s=d.scalar(select(Station).where(Station.code==x.source_code.upper()));e=d.scalar(select(Station).where(Station.code==x.destination_code.upper()))
    if not s or not e or s.id==e.id:raise HTTPException(400,"Both distinct station codes must exist")
    if d.scalar(select(Train).where(Train.train_number==x.train_number)):raise HTTPException(409,"Train number already exists")
    t=Train(**x.model_dump(exclude={"source_code","destination_code"}),source_station_id=s.id,destination_station_id=e.id);d.add(t);d.commit();return {"message":"Train created","train_number":t.train_number}
@app.patch("/admin/trains/{number}")
def edit(number:str,x:TrainPatch,_:User=Depends(admin),d:Session=Depends(get_db)):
    t=d.scalar(select(Train).where(Train.train_number==number))
    if not t:raise HTTPException(404,"Train not found")
    for k,v in x.model_dump(exclude_none=True).items():setattr(t,k,v)
    d.commit();return {"message":"Train updated"}
@app.get("/stations")
def stations(d:Session=Depends(get_db)):return [{"name":s.name,"code":s.code,"city":s.city}for s in d.scalars(select(Station).order_by(Station.code))]
@app.get("/trains/search")
def search(source:str,destination:str,journey_date:date,d:Session=Depends(get_db)):
    if journey_date<date.today():raise HTTPException(400,"Journey date cannot be in the past")
    s=d.scalar(select(Station).where(Station.code==source.upper()));e=d.scalar(select(Station).where(Station.code==destination.upper()))
    if not s or not e:raise HTTPException(404,"Station not found")
    ts=d.scalars(select(Train).where(Train.source_station_id==s.id,Train.destination_station_id==e.id,Train.is_active==True)).all()
    return {"journey_date":journey_date,"total_trains":len(ts),"trains":[{"train_number":t.train_number,"name":t.name,"departure_time":t.departure_time,"arrival_time":t.arrival_time,"fare":float(t.fare),"available_seats":t.available_seats}for t in ts]}
def view(b,d):
    t=d.get(Train,b.train_id);return {"pnr":b.pnr,"train_number":t.train_number,"journey_date":b.journey_date,"passengers":b.passengers,"total_fare":float(b.total_fare),"status":b.status,"payment_status":b.payment_status}
@app.post("/bookings",status_code=201)
def book(x:BookIn,u:User=Depends(user),d:Session=Depends(get_db)):
    if x.journey_date<date.today():raise HTTPException(400,"Journey date cannot be in the past")
    # This conditional update is atomic: concurrent requests cannot oversell seats.
    n=d.execute(update(Train).where(Train.train_number==x.train_number,Train.is_active==True,Train.available_seats>=x.passengers).values(available_seats=Train.available_seats-x.passengers)).rowcount
    if not n:d.rollback();raise HTTPException(409,"Train unavailable or insufficient seats")
    t=d.scalar(select(Train).where(Train.train_number==x.train_number));b=Booking(pnr="RC"+secrets.token_hex(5).upper(),user_id=u.id,train_id=t.id,journey_date=x.journey_date,passengers=x.passengers,total_fare=float(t.fare)*x.passengers);d.add(b);d.commit();d.refresh(b);return view(b,d)
@app.get("/bookings")
def bookings(u:User=Depends(user),d:Session=Depends(get_db)):return [view(b,d)for b in d.scalars(select(Booking).where(Booking.user_id==u.id).order_by(Booking.created_at.desc()))]
@app.post("/bookings/{pnr}/cancel")
def cancel(pnr:str,u:User=Depends(user),d:Session=Depends(get_db)):
    b=d.scalar(select(Booking).where(Booking.pnr==pnr,Booking.user_id==u.id))
    if not b:raise HTTPException(404,"Booking not found")
    if b.status!="CONFIRMED":raise HTTPException(409,"Booking is already cancelled")
    b.status="CANCELLED";d.execute(update(Train).where(Train.id==b.train_id).values(available_seats=Train.available_seats+b.passengers));d.commit();return {"message":"Booking cancelled","pnr":pnr}
