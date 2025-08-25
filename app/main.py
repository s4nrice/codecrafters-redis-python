import asyncio
from app.resp_stream import RESPStream
from app.command_handler import CommandHandler
from app.resp_types.resp_errors import InternalServerError, RESPError

HOST = 'localhost'
PORT = 6379

db = {}
blpop_queue = {}


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    
    stream = RESPStream(reader=reader)
    command_handler = CommandHandler(writer, db, blpop_queue)

    async for cmd in stream:
        try:
            await command_handler.handle_cmd(cmd)
        
        except RESPError as e:
            writer.write(e.encode())
            await writer.drain()
        
        # except Exception:
        #     writer.write(InternalServerError().encode())
        #     await writer.drain()
        
    writer.close()
    await writer.wait_closed()

async def main():
    server = await asyncio.start_server(client_connected_cb=handle_client, host=HOST, port=PORT)
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main())
