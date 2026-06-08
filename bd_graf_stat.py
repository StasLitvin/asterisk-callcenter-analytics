from datetime import datetime
from sqlalchemy import create_engine, Column, String, Text, DateTime, JSON, Enum, CheckConstraint, Integer
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import MetaData, inspect, and_
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import TypeDecorator, Text
import enum
from mysql_graf import cdr_table, cel_table
import psycopg2

DATABASE_URL = f"postgresql+psycopg2://root:PASSWORD@localhost:5432/newdb?client_encoding=utf8"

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

class CallsStat_good(Base):
    __tablename__ = "calls_stat_good"

    id_numbers = Column(Integer, primary_key=True)
    out_count = Column(Integer, nullable=False)
    inc_count = Column(Integer, nullable=False)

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

def main():
    Session = sessionmaker(bind=engine)
    session = Session()
    cdr = cdr_table()
    cel = cel_table()

    for call in cdr:
        call_to_update = session.query(CallsStat).filter(
            CallsStat.id == call[0]
        ).first()

        if call_to_update:
            update_events(call, call_to_update, cdr, cel)
            session.commit()
            if call[-2] == 'ANSWERED' and call[3] == '8002':
                print(call)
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

if __name__ == "__main__":
    main()
