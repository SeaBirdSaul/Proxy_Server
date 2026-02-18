import socket
import threading



def handle_client_request(client_socket):
    print("Received request:\n")
    request = b''
    client_socket.setblocking(False)
    while True:
        try:
            data = client_socket.recv(1024)
            request = request + data
            print(f"{data.decode('utf-8')}")
        except:
            break


host, port = extract_host_port_from_request(request)
destination_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
destination_socket.connect((host,port))
destination_socket.sendall(request)
print("Received response:\n")
while True:
    data = destination_socket.recv(1024)
    

# Init socket server and binds
port = 8080
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('127.0.0.1', port))
server.listen(10)



def extract_host_port_from_request(request):
    host_string_start = request.find(b'Host') + len(b'Host')
    host_string_end = request.find(b'\r\n', host_string_start)
    host_string = request[host_string_start:host_string_end].decode('utf-8')
    webserver_pos = host_string.find("/")
    if webserver_pos == -1:
        webserver_pos = len(host_string)
    port_pos = host_string.find(":")
    if port_pos == -1 or webserver_pos < port_pos:
        port = 80
        host = host_string[:webserver_pos]
    else:
        port = int((host_string[(port_pos + 1):])[:webserver_pos - port_pos - 1])
        host = host_string[:port_pos]
    return host, port




while True:
    client_socket, addr = server.accept()
    print(f"Accepted connection from {addr[0]}:{addr[1]}")
    client_handler = threading.Thread(target=handle_client_request, args=(client_socket,))
    client_handler.start()

