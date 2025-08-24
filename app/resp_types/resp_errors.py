class RESPError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.err_type = "ERR"
        self.message = message

    def encode(self) -> bytes:
        return f"-{self.err_type} {self.message}\r\n".encode()
    

class RESPParseError(RESPError):
    def __init__(self, message: str):
        super().__init__(message)
        self.err_type = "PARSE_ERR"


class RESPHandleCMDError(RESPError):
    def __init__(self, message: str):
        super().__init__(message)
        self.err_type = "HANDLE_CMD_ERR"


class InternalServerError(RESPError):
    def __init__(self):
        super().__init__("internal server error")
        