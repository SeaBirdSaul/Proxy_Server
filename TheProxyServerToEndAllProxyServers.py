import socket
import sys 
from _thread import *
from decouple import config
import argparse
import threading
import time

blocked_urls = set()
cache = {} # temp cache

# Connecting server to port - Catches when failed to connect
try: 
    listening_port = config('PORT', cast=int, default=8080)
except KeyboardInterrupt:
    print("\n[*] KING JULIAN HAS HIT A BUTTON!!!")
    print("[*] WE ARE LEAVING NOW!!!")
    sys.exit()

# Creates a buffer_size for the server to use when receiving chunks
parser = argparse.ArgumentParser()
parser.add_argument('--max_conn', help="Maximum allowed connections", default=5, type=int)
parser.add_argument('--buffer_size', help="Number of samples to be used", default=8192, type=int)
args = parser.parse_args()
max_connection = args.max_conn
buffer_size = args.buffer_size

# Runs server start up and creates threads
def start():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(('127.0.0.1', listening_port))
        sock.listen(max_connection)
        print("[*] KINGGGG JULIANNNNN, WE HAVE A CONNECTION!!!! [%d]"%(listening_port))
        while True:
            try: 
                conn, addr = sock.accept()
                data = conn.recv(buffer_size)
                start_new_thread(conn_string, (conn, data, addr))
            except KeyboardInterrupt:
                sock.close()
                print("\n[*] WE ARE CRASHING UNGRACEFULLY")
                sys.exit(1)
    except Exception as e:
        print("[*] OH NO KING JULIAN, WE ARE ALONE FOREVER :(")
        print(e)
        sys.exit(2)

# Splits the requests into thier URL strings and checks if it is HTTP or HTTPS, also checks if it is on blocked_urls list
def conn_string(conn, data, addr):
    try: 
        first_line = data.split(b'\n')[0]
        spare_URL = first_line
        spare_URL = spare_URL.split(b' ')
        url = first_line.split()[1]
        http_pos = url.find(b'://')
        if (http_pos==-1):
            temp=url
        else:
            temp = url[(http_pos+3):]
        port_pos = temp.find(b':')
        webserver_pos = temp.find(b'/')
        if webserver_pos == -1:
            webserver_pos = len(temp)
        webserver = ""
        port = -1
        if(port_pos == -1 or webserver_pos < port_pos):
            port = 80
            webserver = temp[:webserver_pos]
        else: 
            port = int((temp[port_pos + 1:])[:webserver_pos - port_pos - 1])
            webserver = temp[:port_pos]
        spare_URL = spare_URL[1]
        print("Requested File ", spare_URL)
        method = spare_URL.split(b" ")[0]
        buffer = 1024
        if addr[0] in blocked_urls:
            print("Blocked URL")
            return
        else:
            if method == b"CONNECT": # HTTPS
                proxy_server_https(webserver, port, conn, data, addr, buffer, spare_URL)
            else: # HTTP
                proxy_server_http(webserver, port, conn, data, addr, buffer, spare_URL)
    except Exception:
        pass

# Sets up the proxy server for HTTPS requests
def proxy_server_https(self, webserver, port, conn, request, addr, buffer_size, requested_file):
    requested_file = requested_file.replace(b".", b"_").replace(b"http://", b"_").replace(b"/", b"")
    # Use try except to check cache if implemented
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # If sucessful
        s.connect((webserver, port))
        reply = "HTTP/1.0 200 Connection established\r\n"
        reply += "\r\n"
        conn.sendall(reply.encode())
    except socket.error as err:
        pass
    conn.setblocking(0)
    s.setblocking(0)
    while True:
        try:
            request = conn.recv(buffer_size)
            s.sendall(request)
        except socket.error as err:
            pass
        try:
            reply = s.recv(buffer_size)
            conn.sendall(reply)
        except socket.error as e:
            pass

# Sets up the proxy server for HTTP requests
def proxy_server_http(self, webserver, port, conn, request, addr, buffer_size, requested_file):
    requested_file = requested_file.replace(b".", b"_").replace(b"http://", b"_").replace(b"/", b"")
    # Use try except to check cache if implemented
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((webserver, port))
        s.send(request)
        # Makefile for socket
        file_object = s.makefile('wb', 0)
        file_object.write(b"GET " + b"http://" + requested_file + b" HTTP/1.0\n\n")
        # Read the response into buffer
        file_object = s.makefile('rb', 0)
        buff = file_object.readlines()
        temp_file = open(b"cache/" + requested_file, "wb+")
        for i in range(0, len(buff)):
            temp_file.write(buff[i])
            conn.send(buff[i])
        s.close()
        conn.close()

    except Exception as e:
        return

# Adds to blocked_urls list
def block_url(url):
    blocked_urls.add(url)
    print(f"URL {url} has been blocked.")

# Removes from blocked_urls list
def unblock_url(url):
    blocked_urls.discard(url)
    print(f"URL {url} has been unblocked.")

# Handles commands for blocking and unblocking urls
def manage_console():
    while True:
        command = input("Enter command (block/unblock): ")
        if command.startswith("block"):
            url = command.split(" ")[1]
            block_url(url)
        elif command.startswith("unblock"):
            url = command.split(" ")[1]
            unblock_url(url)
        else:
            print("THAT IS THE WRONG COMMAND KING JULIAN!!!")

management_thread = threading.Thread(target=manage_console)
management_thread.start()

if __name__ == "__main__":
    start()