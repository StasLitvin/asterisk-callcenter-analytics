import asyncio
from panoramisk import Manager
import re
import time
from sqlalchemy import create_engine, Column, String, Text, DateTime, JSON, Enum, CheckConstraint, Integer
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import MetaData, inspect
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import TypeDecorator, Text
import enum
from mysql_graf import cdr_table, cel_table
import psycopg2
import traceback
from datetime import datetime

gue_prim = ['1038',
            '1620',
            '1496',
            '1146',
            '1238',
            '1620',
            '1496',
            '1146',
            '1238',
            '1038',
            '1146',
            '1270', '1247', '1549', '1550', '1929', '3191', '3192', '1283', '1064', '1060', '1995', '1955', '1413',
            '1150', '1152', '1116', '1175', '2257', '3044', '3114', '3230', '4056', '1121', '1122', '1215', '1375',
            '1105', '1175', '2253', '2368', '2255', '2256', '2258', '2288', '2287', '2289', '2240', '2366', '2285',
            '2256', '2285', '2257', '3042', '3043', '3045', '3110', '3044', '3114', '3230', '4051', '4059', '4068',
            '4060', '4057', '4054', '4052', '4056', '4053']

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

class QueueStat(Base):
    __tablename__ = "queue_stat"

    id = Column(String(255), primary_key=True)
    date_time = Column(DateTime(timezone=True), nullable=False)
    holdtime = Column(Integer, nullable=False)
    completed = Column(Integer, nullable=False)
    abandoned = Column(Integer, nullable=False)
    talkTime = Column(Integer, nullable=False)
    agents_true = Column(Integer, nullable=False)
    agents = Column(Integer, nullable=False)
    count_entry = Column(Integer, nullable=False)
    time_wait_entry = Column(Integer, nullable=False)

class StatEntry(Base):
    __tablename__ = "stat_entry"

    number = Column(String(255), nullable=False, primary_key=True)
    wait = Column(Integer, nullable=False)
    queue = Column(String(255), nullable=False)

class StatMember(Base):
    __tablename__ = "stat_member"

    number = Column(String(255), nullable=False, primary_key=True)
    lastcall = Column(String(255), nullable=False)
    status = Column(String(255), nullable=False)
    fio = Column(String(255))

def drop_table(name_table):
    metadata = MetaData()
    metadata.reflect(bind=engine)
    if name_table in metadata.tables:
        metadata.tables[name_table].drop(engine, checkfirst=True)

def drop_table_stat_member():
    metadata = MetaData()
    metadata.reflect(bind=engine)
    if 'stat_member' in metadata.tables:
        metadata.tables['stat_member'].drop(engine, checkfirst=True)

def create_table(name_table):
    inspector = inspect(engine)
    if not inspector.has_table(name_table):
        try:
            Base.metadata.create_all(engine)
            print("Таблицы успешно созданы")
        except Exception as e:
            print(f"Ошибка при создании таблиц: {str(e)}")
    else:
        print("Таблицы уже существуют")

def create_table_stat():
    inspector = inspect(engine)
    if not inspector.has_table("stat_member"):
        try:
            Base.metadata.create_all(engine)
            print("Таблицы успешно созданы")
        except Exception as e:
            print(f"Ошибка при создании таблиц: {str(e)}")
    else:
        print("Таблицы уже существуют")

numbers = [
    '8006', '1890', '8001', '8004', '1873', '8003', '1879', '8010', '8008', '8262',
    '1878', '8005', '8002', '1875', '8013',
    '31118', '31123', '31101', '1904', '8261', '31102', '31103', '31104', '31105',
    '31106', '31109', '31110', '31111', '31112', '31113', '1270', '1247', '1549', '1550', '1929', '3191', '3192',
    '1283', '1064', '1060', '1995', '1955', '1413', '1150', '1152',
    '1116', '1175', '2257', '3044', '3114', '3230', '4056', '1121', '1122', '1215', '1375', '1105', '1175', '2253',
    '2368', '2255', '2256', '2258', '2288', '2287', '2289', '2240', '2366', '2285', '2256', '2285', '2257', '3042',
    '3043', '3045', '3110', '3044', '3114', '3230', '4051', '4059', '4068', '4060', '4057', '4054', '4052', '4056',
    '4053'
]

create_table_stat()
create_table('queue_stat')

async def get_agents():
    while True:
        manager = Manager(
            host='172.16.208.59',
            port=5038,
            username='amiuser',
            secret='',
        )
        await manager.connect()

        response = await manager.send_action({
            'Action': 'QueueStatus'
        })
        l = []
        if isinstance(response, dict):
            response = [response]
        elif not isinstance(response, list):
            print(f"Неожиданный формат ответа: {type(response)}")
            response = []
        for queue in response:
            s = str(queue)
            pairs = s.split("=")
            answer_pred = pairs[0]
            d = {}
            for i in range(1, len(pairs)):
                d[answer_pred] = pairs[i].split("' ")[0].split("'")[-1]
                if i == len(pairs) - 1:
                    break
                answer_pred = pairs[i].split("' ")[-1].split("'")[-1]
            l.append(d)
        count_queue = 0
        wait_queue = 0
        drop_table('stat_entry')
        create_table('stat_entry')
        num = []
        for i in l:
            if 'Event' in i and 'Queue' in i:
                if i['Event'] == "QueueEntry" and (
                        i['Queue'] in ['1640', '1141', '1888', '1887', '1870'] or Location in gue_prim) and i[
                    'CallerIDName'] not in num:
                    Session = sessionmaker(bind=engine)
                    session = Session()
                    count_queue += 1
                    print(i)
                    wait_queue += int(i['Wait'])
                    num.append(i['CallerIDName'])
                    new_entry = StatEntry(
                        number=i['CallerIDName'],
                        wait=i['Wait'],
                        queue=i['Queue']
                    )
                    session.add(new_entry)
                    session.commit()
        print("________________________________________")
        agents = []
        print(agents)
        status = {
            '0': 'Статус устройства неизвестен',
            '1': 'Устройство свободно',
            '2': 'Устройство занято вызовом',
            '3': 'Устройство занято',
            '4': 'Устройство недействительно',
            '5': 'Устройство недоступно',
            '6': 'Устройство звонит',
            '7': 'Устройство звонит',
            '8': 'Вызов на устройстве поставлен на удержание'
        }
        fio_number = {
            '8006': 'Васильева Евгения Юрьевна',
            '1890': 'Лепехина Александра Вячеславовна',
            '8001': 'Лепехина Александра Вячеславовна',
            '8004': 'Торгашина Алина Михайловна',
            '1873': 'Никифорова Елена Николаевна',
            '8003': 'Бичун Наталья Сергеевна',
            '1879': 'Гришаев Дмитрий Александрович',
            '8010': 'Гурьева Татьяна Евгеньевна',
            '8008': 'Гасымов Ильяс Джабир Оглы',
            '8262': 'Петров Михаил Викторович',
            '1878': 'Ядыкина Любовь Станиславовна',
            '8005': 'Гасымов Ильяс Джабир Оглы',
            '8002': 'Пушка Наталья Анатольевна',
            '1875': 'Никифорова Елена Николаевна',
            '8013': 'Акирова Гузяль Тимербулатовна',
            '31118': 'Цветкова Владислава Андреевна',
            '31123': 'Сошкин Александр Александрович',
            '31101': 'Ракитина Екатерина Анатольевна',
            '1904': 'Чурикова Екатерина',
            '8261': 'Сусанина Наталья Борисовна',
            '31102': 'Тагирова Зарипат',
            '31103': 'Текутьева Елизавета',
            '31104': 'Арляпова Арина Романовна',
            '31105': 'Кукушкина Юлия Андреевна',
            '31106': 'Пинегина Лилия Владимировна',
            '31109': 'Прохорова Татьяна Вадимовна',
            '31110': 'Прудникова Елена Валентиновна',
            '31111': 'Матросова Евгения Владимировна',
            '31112': 'Надеев Иван Дмитриевич',
            '31113': 'Есингалиева Жанна Талгатовна',
            '1929': 'Волкова Екатерина Николаевна'
        }

        queue = ['1870']
        stats_members = []
        queue_1640 = []
        for i in l:
            stats_member = {}
            for j in numbers:
                if 'Location' in i:
                    print(i['Location'])
                    if len(i['Location'].split('/')) > 1:
                        Location = i['Location'].split('/')[1].split('@')[0]
                    else:
                        Location = '0'
                    if j == Location:
                        print(i)
                        stats_member['Location'] = Location
                        stats_member['LastCall'] = time.ctime(int(i['LastCall']))
                        stats_member['Status'] = status[i['Status']]
                        stats_members.append(stats_member)
                        agents.append(i)
                    if i['Queue'] in ['1640', '1141', '1888', '1887'] or Location in gue_prim:
                        if Location not in queue_1640 and Location != '0':
                            print(i)
                            stats_member['Location'] = Location
                            stats_member['LastCall'] = time.ctime(int(i['LastCall']))
                            stats_member['Status'] = status[i['Status']]
                            stats_member['Name'] = i['Name']
                            stats_members.append(stats_member)
                            agents.append(i)
                            queue_1640.append(Location)
        print(stats_members)
        print(queue_1640)
        stat_true = 0
        stat_agent = 0
        for i in agents:
            if i['Status'] == '1':
                stat_true += 1
            if i['Status'] != '5' and i['Status'] != '0':
                stat_agent += 1
        print("________________________________________")
        for stats_member in stats_members:
            Session = sessionmaker(bind=engine)
            session = Session()
            stat_to_update = session.query(StatMember).filter(
                StatMember.number == stats_member['Location']
            ).first()

            if stat_to_update:
                print(stats_member)
                update_stat_member(stats_member, stat_to_update, fio_number)
                session.commit()
            else:
                print(stats_member)
                if stats_member['Location'] in fio_number:
                     fio_stats= fio_number[stats_member['Location']]
                elif 'Name' in stats_member:
                    fio_stats=stats_member['Name']
                else:
                    fio_stats=stats_member['Location']

                new_member = StatMember(
                    number=stats_member['Location'],
                    lastcall=stats_member['LastCall'],
                    status=stats_member['Status'],
                    fio=fio_stats)
                session.add(new_member)
                session.commit()
        params = {}
        for j in l:
            if 'Queue' in j:
                if (i['Queue'] in ['1640', '1141', '1888', '1887', '1870'] or Location in gue_prim) and j[
                    'Event'] == 'QueueParams':
                    print(j)
                    params = j
            elif 'Event' in j:
                if ((Location in gue_prim) and j['Event'] == 'QueueParams'):
                    print(j)
                    params = j
        Session = sessionmaker(bind=engine)
        session = Session()
        stat_to_update = session.query(QueueStat).filter(
            QueueStat.id == '1'
        ).first()

        if stat_to_update:
            print(params)
            update_events(params, stat_to_update, agents, stat_true, stat_agent, count_queue, wait_queue)
            session.commit()
            print(params)
        else:
            print(params)
            new_call = QueueStat(
                id=1,
                date_time=datetime.now(),
                holdtime=int(params['Holdtime']) if 'Holdtime' in params else "",
                completed=(int(params['Completed'])) if 'Completed' in params else "",
                abandoned=int(params['<Message Abandoned']) if '<Message Abandoned' in params else "",
                talkTime=int(params['TalkTime']) if 'TalkTime' in params else "",
                agents_true=stat_true,
                agents=stat_agent,
                count_entry=count_queue,
                time_wait_entry=wait_queue,
            )
            session.add(new_call)
            session.commit()

        manager.close()
        await asyncio.sleep(5)
        print(datetime.now())

def update_stat_member(stats_member, stat_to_update, fio_number):
    if stats_member['Location'] in fio_number:
        fio_stats = fio_number[stats_member['Location']]
    elif 'Name' in stats_member:
        fio_stats = stats_member['Name']
    else:
        fio_stats = stats_member['Location']
    stat_to_update.number = stats_member['Location'],
    stat_to_update.lastcall = stats_member['LastCall'],
    stat_to_update.status = stats_member['Status'],
    stat_to_update.fio = fio_stats

def update_events(params, stat_to_update, agents, stat_true, stat_agent, count_queue, wait_queue):
    stat_to_update.id = 1,
    stat_to_update.date_time = datetime.now(),
    stat_to_update.holdtime = params['Holdtime'] if 'Holdtime' in params else stat_to_update.holdtime,
    stat_to_update.completed = params['Completed'] if 'Completed' in params else stat_to_update.completed,
    stat_to_update.abandoned = params[
        '<Message Abandoned'] if '<Message Abandoned' in params else stat_to_update.abandoned,
    stat_to_update.talkTime = params['TalkTime'] if 'TalkTime' in params else stat_to_update.talkTime,
    stat_to_update.agents_true = stat_true,
    stat_to_update.agents = stat_agent,
    stat_to_update.count_entry = count_queue,
    stat_to_update.time_wait_entry = wait_queue,

def log_error(error_message):
    with open('error_log.txt', 'a', encoding='utf-8') as f:
        f.write(f"[{datetime.now()}] {error_message}\n")

async def safe_run():
    while True:
        try:
            await get_agents()
        except Exception as e:
            error_trace = traceback.format_exc()
            print(f"Произошла ошибка: {e}")
            log_error(error_trace)
            print("Перезапуск через 5 секунд...")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(safe_run())
