from typing import List


class RESPType:
    def encode(self) -> bytes:
        raise NotImplementedError


class SimpleString(RESPType):
    def __init__(self, message: str):
        self.message = message

    def encode(self) -> bytes:
        return f"+{self.message}\r\n".encode()
    

class Integer(RESPType):
    def __init__(self, message: int):
        self.message = message

    def encode(self) -> bytes:
        return f":{self.message}\r\n".encode()
    

class BulkString(RESPType):
    def __init__(self, message: str):
        self.message = message

    def encode(self) -> bytes:
        return f"${len(self.message)}\r\n{self.message}\r\n".encode()
    

class NullBulkString(RESPType):
    def encode(self) -> bytes:
        return f"$-1\r\n".encode()
    

class Array(RESPType):
    def __init__(self, message: List[RESPType]):
        self.message = message

    def encode(self) -> bytes:
        encoded_str = f"*{len(self.message)}\r\n".encode()
        for elem in self.message:
            encoded_str += elem.encode()
        return encoded_str
    