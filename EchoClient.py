import socket

HOST = "127.0.0.1"
PORT = 64532

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT)) # Lets Client connect to Server using the supplied ports and address
    s.sendall(b"Hello, world") # Sends server a message "hello, world"
    data = s.recv(1024)

print(f"Received {data!r}")