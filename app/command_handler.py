from asyncio import StreamWriter
import time

class CommandHandler:

    NULL_BULK_STRING = b'$-1\r\n'

    def __init__(self, writer: StreamWriter, db: dict):
        self.writer = writer
        self.db = db
        self.commands = {
            'PING': self._ping,
            'ECHO': self._echo,
            'GET': self._get,
            'SET': self._set,
        }

    def handle_cmd(self, cmd_list: list):
        command = cmd_list[0].upper()
        func = self.commands.get(command)

        if func:
            func(cmd_list)
        else:
            self.writer.write(b'-ERR unknown command\r\n')

    def _encode_simple_string(self, message: str):
        return f'+{message}\r\n'.encode()

    def _encode_bulk_string(self, message: str):
        return f'${len(message)}\r\n{message}\r\n'.encode()

    def _ping(self, _) -> None:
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

        if value is not None and (value[1] > time.time() or value[1] == 0):
            self.writer.write(self._encode_bulk_string(value[0]))
        else:
            self.writer.write(self.NULL_BULK_STRING)
        
    def _set(self, cmd_list: list) -> None:
        if len(cmd_list) < 3:
            return None 
        
        key, value = cmd_list[1:3]

        options = {}
        for i in range(3, len(cmd_list), 2):
            option = cmd_list[i].upper()
            option_val = cmd_list[i + 1]
            options[option] = option_val

        if expire_period := options.get('PX'):
            self.db[key] = (value, time.time() + int(expire_period) / 1000)
        
        else:
            self.db[key] = (value, 0)

        self.writer.write(self._encode_simple_string('OK'))
    
    