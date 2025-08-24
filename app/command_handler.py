from asyncio import StreamWriter

class CommandHandler:

    def __init__(self, writer: StreamWriter, db: dict):
        self.writer = writer
        self.db = db

    def handle_cmd(self, cmd_list: list):
        command = cmd_list[0].upper()

        match command:
            
            case 'PING':
                self._ping()

            case 'ECHO':
                self._echo(cmd_list)
            
            case 'GET':
                self._get(cmd_list)

            case 'SET':
                self._set(cmd_list)

            case _:
                raise ValueError(f'Incorrect command: {command}')

    def _encode_simple_string(self, message: str):
        return f'+{message}\r\n'.encode()

    def _encode_bulk_string(self, message: str):
        return f'${len(message)}\r\n{message}\r\n'.encode()

    def _ping(self) -> None:
        self.writer.write(self._encode_simple_string('PONG'))
    
    def _echo(self, cmd_list: list) -> None:
        if len(cmd_list) != 2:
            return None
        
        msg = cmd_list[1]
        self.writer.write(self._encode_bulk_string(msg))
    
    def _get(self, cmd_list: list) -> None:
        if len(cmd_list) != 2:
            return None
        
        key = cmd_list[1]
        value = self.db.get(key)
        self.writer.write(self._encode_bulk_string(value))
    
    def _set(self, cmd_list: list) -> None:
        if len(cmd_list) < 3:
            return None 
        
        key, value = cmd_list[1:3]
        self.db[key] = value
        self.writer.write(self._encode_simple_string('OK'))
    
    