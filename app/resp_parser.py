class RESPParser:
    def __init__(self):
        self.buffer = b""

    def feed(self, data: bytes) -> None:
        self.buffer += data
    
    def parse(self):
        
        if not self.buffer:
            return None

        data_type = chr(self.buffer[0])
        self.buffer = self.buffer[1:]

        match data_type:
            case '+':
                return self._parse_simple_string()
            case '-':
                return self._parse_simple_error()
            case ':':
                return self._parse_integer()
            case '$':
                return self._parse_bulk_string()
            case '*':
                return self._parse_array()
            case _:
                raise ValueError(f'Incorrect RESP data type: {data_type}')


    def _read_line(self) -> bytes:
        sep = self.buffer.find(b'\r\n')

        if sep == -1:
            return None
        
        data = self.buffer[:sep]
        self.buffer = self.buffer[sep + 2:]

        return data

    def _read_exact(self, size: int) -> bytes:
        if size + 2> len(self.buffer):
            return None
        
        data = self.buffer[:size]
        self.buffer = self.buffer[size + 2:]
        return data

    def _parse_simple_string(self) -> str:
        data = self._read_line()
        if data is None:
            return None
        
        return data.decode()

    def _parse_simple_error(self) -> Exception:
        data = self._read_line()
        if data is None:
            return None
        
        return Exception(data.decode())

    def _parse_integer(self) -> int:
        data = self._read_line()
        if data is None:
            return None
        
        return int(data.decode())

    def _parse_bulk_string(self) -> str:
        data = self._read_line()
        if data is None:
            return None

        size = int(data.decode())

        if size == -1:
            return None

        data = self._read_exact(size=size)
        if data is None:
            return None

        return data.decode()


    def _parse_array(self) -> list:
        data = self._read_line()
        if data is None:
            return None
        
        size = int(data)
        array = []

        for _ in range(size):
            item = self.parse()
            if item is None:
                return None
            
            array.append(item)

        return array
