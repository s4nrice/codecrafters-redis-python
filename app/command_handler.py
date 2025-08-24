from asyncio import StreamWriter
import time

from app.resp_types.resp_errors import RESPHandleCMDError
from app.resp_types.resp_types import BulkString, NullBulkString, RESPType, SimpleString, Integer, Array

class CommandHandler:

    def __init__(self, writer: StreamWriter, db: dict):
        self.writer = writer
        self.db = db
        self.commands = {
            'PING': self._ping,
            'ECHO': self._echo,
            'GET': self._get,
            'SET': self._set,
            'RPUSH': self._rpush,
            'LPUSH': self._lpush,
            'LRANGE': self._lrange,
            'LLEN': self._llen,
            'LPOP': self._lpop,
        }


    async def handle_cmd(self, cmd_list: list):
        command = cmd_list[0].upper()
        func = self.commands.get(command)

        if not func:
            raise RESPHandleCMDError("unknown command")     

        response = await func(cmd_list)
        if response is not None:
            await self._send(response)
    

    async def _send(self, resp_type: RESPType) -> None:
        self.writer.write(resp_type.encode())
        await self.writer.drain()


    def _is_expired(self, value: int) -> bool:
        _, expire_at = value
        return expire_at != 0 and expire_at <= time.time()


    async def _ping(self, _) -> SimpleString:
        return SimpleString('PONG')
    

    async def _echo(self, cmd_list: list) -> BulkString:
        if len(cmd_list) != 2:
            raise RESPHandleCMDError("wrong number of ECHO arguments")
        
        msg = cmd_list[1]
        return BulkString(msg)
    

    async def _get(self, cmd_list: list) -> RESPType:
        if len(cmd_list) != 2:
            raise RESPHandleCMDError("wrong number of GET arguments")
        
        key = cmd_list[1]
        value = self.db.get(key)

        if value is None or self._is_expired(value):
            return NullBulkString()

        else:
            return BulkString(value[0])
        

    async def _set(self, cmd_list: list) -> SimpleString:
        if len(cmd_list) < 3:
            raise RESPHandleCMDError("wrong number of SET arguments")
        
        key, value = cmd_list[1:3]

        if (len(cmd_list) - 3) % 2 != 0:
            raise RESPHandleCMDError("syntax error")

        options = {}
        for i in range(3, len(cmd_list), 2):
            option = cmd_list[i].upper()
            option_val = cmd_list[i + 1]
            options[option] = option_val

        if expire_period := options.get('PX'):
            try:
                expire_ms = int(expire_period)
                if expire_ms <= 0:
                    raise RESPHandleCMDError("invalid PX value, must be > 0")
                expire_time = time.time() + expire_ms / 1000

            except ValueError:
                raise RESPHandleCMDError("PX value is not an integer")

            self.db[key] = (value, expire_time)
        
        else:
            self.db[key] = (value, 0)

        return SimpleString('OK')
    
    
    async def _rpush(self, cmd_list: list) -> Integer:
        if len(cmd_list) < 3:
            raise RESPHandleCMDError("wrong number of RPUSH arguments")
        
        key = cmd_list[1]
        values = cmd_list[2:]

        self.db[key] = self.db.get(key, [])
        self.db[key].extend(values)

        return Integer(len(self.db.get(key)))
    

    async def _lpush(self, cmd_list: list) -> Integer:
        if len(cmd_list) < 3:
            raise RESPHandleCMDError("wrong number of LPUSH arguments")
        
        key = cmd_list[1]
        values = cmd_list[2:]
        values.reverse()

        self.db[key] = self.db.get(key, [])
        self.db[key] = values + (self.db[key])

        return Integer(len(self.db.get(key)))


    async def _lrange(self, cmd_list: list) -> Array:
        if len(cmd_list) != 4:
            raise RESPHandleCMDError("wrong number of LRANGE arguments")
        
        key = cmd_list[1]

        try:
            start = int(cmd_list[2])
            stop = int(cmd_list[3])
        
        except ValueError:
            raise RESPHandleCMDError("index values must be integers")

        lst = self.db.get(key, [])
        
        if start < 0:
            start = len(lst) + start
        
        if stop < 0:
            stop = len(lst) + stop

        if start < 0:
            start = 0
        
        if stop < 0:
            return Array([])

        if start >= len(lst) or start > stop:
            return Array([])
        
        if stop >= len(lst):
            stop = len(lst) - 1
        
        return Array([BulkString(elem) for elem in lst[start:stop + 1]])
    

    async def _llen(self, cmd_list: list) -> Integer:
        if len(cmd_list) != 2:
            raise RESPHandleCMDError("wrong number of LLEN arguments")

        key = cmd_list[1]

        return Integer(len(self.db.get(key, [])))
    

    async def _lpop(self, cmd_list: list) -> BulkString | Array | NullBulkString:
        if len(cmd_list) not in [2, 3]:
            raise RESPHandleCMDError("wrong number of LPOP arguments")
        
        key = cmd_list[1]

        if not self.db.get(key):
            return NullBulkString()

        if len(cmd_list) == 2:
            pop_elem = self.db[key][0]
            self.db[key] = self.db[key][1:]
            return BulkString(pop_elem)

        else:
            try:
                count = int(cmd_list[2])
                if count > len(self.db.get(key)):
                    raise RESPHandleCMDError("count must be less than list length")

            except ValueError:
                raise RESPHandleCMDError("count must be integer")

            pop_elems = self.db[key][:count]
            self.db[key] = self.db[key][count:]
            return Array([BulkString(elem) for elem in pop_elems])
