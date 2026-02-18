import socket

HOST = "127.0.0.1" # Standard loopback interface address (localhost)
PORT = 64532 # Port to listen on (non-privileged ports are > 1023)

# AF_INET is the address family for IPv4
# SOCK_STREAM is the socket type for TCP

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s: # Create a TCP/IP socket object with the given address family and socket type
    s.bind((HOST, PORT)) # Bind the socket to address
    s.listen() # Enable a server to accept connections
    conn, addr = s.accept() # Accept a connection. The return value is a pair (conn, address) where conn is a new socket object usable to send and receive data on the connection, and address is the address bound to the socket on the other end of the connection
    with conn:
        print(f"Connected by {addr}")
        while True:
            data = conn.recv(1024)
            if not data:
                break
            conn.sendall(data)

