from asyncio import StreamReader
from app.resp_parser import RESPParser

class RESPStream:

    def __init__(self, reader: StreamReader, chunk_size: int = 1024):
        self.reader = reader
        self.parser = RESPParser()
        self.chunk_size = chunk_size
        
    def __aiter__(self):
        return self

    async def __anext__(self):
        while True:
            data = self.parser.parse()
            if data is not None:
                return data
            
            chunk = await self.reader.read(self.chunk_size)
            if not chunk:
                raise StopAsyncIteration
            
            self.parser.feed(chunk)