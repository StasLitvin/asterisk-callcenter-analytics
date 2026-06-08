from pyami_asterisk import AMIClient
import asyncio
from collections import defaultdict

agents_data = defaultdict(dict)
collecting_agents = False

def handle_event(event):
    global collecting_agents

    if event.event == 'Agents':
        agent = event.headers.get('Agent')
        agents_data[agent] = {
            'name': event.headers.get('Name'),
            'status': event.headers.get('Status'),
            'logged_in_chan': event.headers.get('LoggedInChan'),
            'last_call': event.headers.get('LastCall')
        }

    if event.event == 'AgentsComplete':
        collecting_agents = False
        print("\nАктуальная информация об агентах:")
        for agent, data in agents_data.items():
            print(f"Агент {agent}: {data['name']}")
            print(f"Статус: {data['status']}")
            print(f"Канал: {data['logged_in_chan']}")
            print(f"Последний звонок: {data['last_call']}\n")

async def get_agents_data(client):
    global collecting_agents

    response = await client.send_command({
        'Action': 'Agents',
        'ActionID': 'GetAgentsList'
    })

    if response.status == 'Success':
        collecting_agents = True
        print("Начато получение данных об агентах...")
    else:
        print("Ошибка при запросе данных об агентах")

async def main():
    client = AMIClient(
        host='172.16.208.59',
        port=5038,
        username='amiuser',
        secret=''
    )

    client.register_event(["Agents", "AgentsComplete"], handle_event)
    print(1)

    await client.connect_ami()

    await get_agents_data(client)

    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
