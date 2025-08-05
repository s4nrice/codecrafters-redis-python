import socket  # noqa: F401


def main():
    server_socket = socket.create_server(("localhost", 6379), reuse_port=True)
    connection, _ = server_socket.accept()

    while connection:
        data = connection.recv(1024)
        if data:
            connection.sendall(b"+PONG\r\n")
        
    server_socket.close()

if __name__ == "__main__":
    main()

