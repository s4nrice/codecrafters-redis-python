import asyncio
from app.respstream import RESPStream

HOST = 'localhost'
PORT = 6379

async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    stream = RESPStream(reader=reader)

    async for cmd in stream:
        
        if isinstance(cmd, list):
            command = cmd[0].upper()

            if command == 'PING':
                writer.write(b'+PONG\r\n')
            
            elif command == 'ECHO' and len(cmd) > 1:
                msg = cmd[1]
                response = f'${len(msg)}\r\n{msg}\r\n'
                writer.write(response.encode())
            
            else:
                writer.write(b'-ERR unknown command\r\n')

        # else:
        #     writer.write(b'-ERR protocol error\r\n')

        await writer.drain()
        
    writer.close()
    await writer.wait_closed()

async def main():
    server = await asyncio.start_server(client_connected_cb=handle_client, host=HOST, port=PORT)
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main())
