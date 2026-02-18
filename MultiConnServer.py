#!/usr/bin/env python3

import sys
import socket
import selectors
import types

sel = selectors.DefaultSelector()


# accept_wrapper funct
def accept_wrapper(sock):
    con, addr = sock.accept() # Should be ready to read
    print(f"Accepted connection from {addr}")
    conn.setblocking(False) # Sets socket to not blocking mode
    data = types.SimpleNamespace(addr=addr, inb=b"", outb=b"")
    events = selectors.EVENT_READ | selectors.EVENT_WRITE 
    sel.register(conn, events, data=data)

# Revised service_connections - Client keeps track of number of bytes received
def service_connection(key, mask):
    sock = key.fileobj
    data = key.data
    if mask & selectors.EVENT_READ:
        recv_data = sock.recv(1024)
        if recv_data:
            print(f"Received {recv_data!r} from connection {data.connid}")
            data.recv_total += len(recv_data)
        if not recv_data or data.recv_total == data.msg_total:
            print(f"Closing connection {data.connid}")
            sel.unregister(sock)
            sock.close()
    if mask & selectors.EVENT_WRITE:
        if not data.outb and data.messages:
            data.outb = data.messages.pop(0)
        if data.outb:
            print(f"Sending {data.outb!r} to connection {data.connid}")
            sent = sock.send(data.outb)
            data.outb = data.outb[sent:]

if len(sys.argv) != 3:
    print(f"Usage: {sys.argv[0]} <host> <port>")
    sys.exit(1)
    
# Sets up socket listening
host, port = sys.argv[1], int(sys.argv[2])
lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
lsock.bind((host, port))
lsock.listen()
print(f"Listening on {(host, port)}")
lsock.setblocking(False) # Stops the socket from blocking 
sel.register(lsock, selectors.EVENT_READ, data=None) # Registers socket so that sel.select() can monitor events. selectors.EVENT_READ lets you read events

# Event loop
try:
    while True:
        events = sel.select(timeout=None) # Blocks until sockets are ready for I/O
        for key, mask in events:
            if key.data is None:
                accept_wrapper(key.fileobj) # Accepts a new connection and makes a socket object and registers it with selector
            else:
                service_connection(key, mask) # Hits if already accepted. Sends both key and mask to service_connection()
except KeyboardInterrupt:
    print("Caught keyboard interrupt, exiting")
finally:
    sel.close()


'''
# OG service_connection funct
def service_connection(key, mask):
    sock = key.fileobj
    data = key.data
    if mask & selectors.EVENT_READ: # If ready to read then this will be true
        recv_data = sock.recv(1024)
        if recv_data:
            data.outb += recv_data # Any data is appended data.outb
        else: # Case for no data being sent
            print(f"Closing connection to {data.addr}")
            sel.unregister(sock) # Makse sure .select() no longer monitor port
            sock.close() # Closes socket if no data is  received
    if mask & selectors.EVENT_WRITE:
        if data.outb:
            print(f"Echoing {data.outb!r} to {data.addr}")
            sent = sock.send(data.outb) # Sends all data in data.outb to client
            data.outb = data.outb[sent:] # Removes sent data from data.outb
'''