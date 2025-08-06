import socket  # noqa: F401
import threading

def handle_client(client_socket: socket.socket):
    while True:
        data = client_socket.recv(1024)
        if not data:
            break
        client_socket.sendall(b"+PONG\r\n")


def main():

    with socket.create_server(("localhost", 6379), reuse_port=True) as server_socket:
        while True: 
            print("Waiting for connetions...")
            connection, addr = server_socket.accept()

            print(f"New connection from {addr}...")
            thread = threading.Thread(target=handle_client, args=(connection,))
            thread.start()

if __name__ == "__main__":
    main()

