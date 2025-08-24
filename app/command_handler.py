from asyncio import StreamWriter

class CommandHandler:

    def __init__(self, writer: StreamWriter, db: dict):
        self.writer = writer
        self.db = db

    async def handle_cmd(self, cmd_list: list):
        command = cmd_list[0].upper()

        match command:
            
            case 'PING':
                await self._ping()

            case 'ECHO':
                await self._echo(cmd_list)
            
            case 'GET':
                await self._get(cmd_list)

            case 'SET':
                await self._set(cmd_list)

            case _:
                raise ValueError(f'Incorrect command: {command}')

    def _encode_simple_string(self, message: str):
        return f'+{message}\r\n'.encode()

    def _encode_bulk_string(self, message: str):
        return f'${len(message)}\r\n{message}\r\n'.encode()

    async def _ping(self) -> None:
        self.writer.write(self._encode_simple_string('PONG'))
        await self.writer.drain()
    
    async def _echo(self, cmd_list: list) -> None:
        if len(cmd_list) != 2:
            return None
        
        msg = cmd_list[1]
        self.writer.write(self._encode_bulk_string(msg))

        await self.writer.drain()
    
    async def _get(self, cmd_list: list) -> None:
        if len(cmd_list) != 2:
            return None
        
        key = cmd_list[1]
        value = self.db.get(key)

        await self.writer.drain(value)
    
    def _set(self, cmd_list: list) -> None:
        if len(cmd_list) < 3:
            return None 
        
        key, value = cmd_list[1:3]

        self.db[key] = value
    
    