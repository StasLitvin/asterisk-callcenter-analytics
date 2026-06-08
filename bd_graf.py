import time
from datetime import datetime
from os.path import split

from sqlalchemy import create_engine, Column, String, Text, DateTime, JSON, Enum, CheckConstraint, Integer
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import MetaData, inspect, and_
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import TypeDecorator, Text
import enum
from mysql_graf import cdr_table, cel_table

import time
import traceback
from datetime import datetime, timedelta
from datetime import timedelta
import psycopg2
import datetime

DATABASE_URL = f"postgresql+psycopg2://postgres:PASSWORD@localhost:5432/postgres?client_encoding=utf8"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    connect_args={
        'options': '-c client_encoding=utf8',
        'application_name': 'GoogleCalendarApp'
    }
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class CallsStat(Base):
    __tablename__ = "calls_stat"

    id = Column(String(255), primary_key=True)
    date_time = Column(DateTime(timezone=True), nullable=False)
    outgoing_number = Column(String(255), nullable=False)
    incoming_number = Column(String(255), nullable=False)
    duration = Column(Integer, nullable=False)
    talk_time = Column(Integer, nullable=False)
    response_time = Column(Integer, nullable=False)
    description = Column(String(255), nullable=False)
    flag_transfer = Column(Integer, nullable=False)

def drop_table():
    metadata = MetaData()
    metadata.reflect(bind=engine)
    if 'calls_stat' in metadata.tables:
        metadata.tables['calls_stat'].drop(engine, checkfirst=True)

def create_table():
    inspector = inspect(engine)
    if not inspector.has_table("calls_stat"):
        try:
            Base.metadata.create_all(engine)
            print("Таблицы успешно созданы")
        except Exception as e:
            print(f"Ошибка при создании таблиц: {str(e)}")
    else:
        print("Таблицы уже существуют")

create_table()

app = []

def main(proh):
    Session = sessionmaker(bind=engine)
    session = Session()
    proh=str(str(proh).split(".")[0])
    print(proh)
    cdr = cdr_table(proh)
    cel = cel_table(proh)

    for call in cdr:
        call_to_update = session.query(CallsStat).filter(
            CallsStat.id == call[0]
        ).first()

        if call_to_update:
            update_events(call, call_to_update, cdr, cel)
            print('update')
            print(call)
            session.commit()
        else:
            print('new')
            print(call)
            flag_transfer = 0
            if call[-1] in cel:
                flag_transfer = 1
                app.append(call[3])
            new_call = CallsStat(
                id=call[0],
                date_time=call[1],
                outgoing_number=call[2],
                incoming_number=call[3],
                duration=call[4],
                talk_time=call[5],
                response_time=call[4] - call[5],
                description=call[6],
                flag_transfer=flag_transfer
            )
            session.add(new_call)
            session.commit()
    session.close()

def update_events(call, call_to_update, cdr, cel):
    flag_transfer = 0
    if call[-1] in cel:
        flag_transfer = 1
        app.append(call[3])
    call_to_update.id = call[0],
    call_to_update.date_time = call[1],
    call_to_update.outgoing_number = call[2],
    call_to_update.incoming_number = call[3],
    call_to_update.duration = call[4],
    call_to_update.talk_time = call[5],
    call_to_update.response_time = call[4] - call[5],
    call_to_update.description = call[6],
    call_to_update.flag_transfer = flag_transfer

def log_error(error_message):
    with open('error_log.txt', 'a', encoding='utf-8') as f:
        f.write(f"[{datetime.datetime.now()}] {error_message}\n")

def run_with_retries(proha):
    k = 1
    while True:
        try:
            main(proha)
            time.sleep(5)
            proha = datetime.datetime.now() - timedelta(minutes=20)
            print(k, proha)
            k += 1
        except Exception as e:
            error_trace = traceback.format_exc()
            print(f"Произошла ошибка: {e}")
            log_error(error_trace)
            print("Перезапуск через 5 секунд...")
            time.sleep(5)

if __name__ == "__main__":
    proha = '2026-06-03 00:00:00'
    run_with_retries(proha)
    "ANSWERED"
    "BUSY"
    "CONGESTION"
    "NO ANSWER"
