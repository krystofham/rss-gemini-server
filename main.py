import socket
import threading
import fetcher
import parser

s = socket.socket()
port = 1965
s.bind(("", port))
s.listen(5)
print("Listening")
clanky = await fetcher.load_all()


def handle_client(c, addr):
    print("Got connection from", addr)

    while True:
        data = c.recv(1024)

        if not data:
            break

        print("Received:", data.decode())

        # Zpracování přijatých dat
        c.send(clanky)
    c.close()


while True:
    c, addr = s.accept()
    print("Got connection from", addr)
    thread = threading.Thread(target=handle_client, args=(c, addr))
    thread.start()
    # Dallsi proces co sbira data a aktualizuje je.
    clanky = await fetcher.load_all()
