import asyncio
from app.resp_stream import RESPStream
from app.command_handler import CommandHandler

HOST = 'localhost'
PORT = 6379

async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    db = {}
    
    stream = RESPStream(reader=reader)
    command_handler = CommandHandler(writer, db)

    async for cmd in stream:
        command_handler.handle_cmd(cmd)
        await writer.drain()
        
    writer.close()
    await writer.wait_closed()

async def main():
    server = await asyncio.start_server(client_connected_cb=handle_client, host=HOST, port=PORT)
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main())
