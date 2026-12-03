import socket
import threading
import fetcher
import parser
import asyncio

s = socket.socket()
port = 1965
s.bind(("", port))
s.listen(5)
print("Listening")
clanky = asyncio.run(fetcher.load_all())


def handle_client(c, addr):
    print("Got connection from", addr)

    data = c.recv(1024)
    try:
        asyncio.run(fetcher.load_all(url=data.decode()))
    except OSError:
        asyncio.run(fetcher.load_all())
    c.send(clanky)
    c.close()


while True:
    c, addr = s.accept()
    print(type(clanky), repr(clanky)[:500])
    print("Got connection from", addr)
    thread = threading.Thread(target=handle_client, args=(c, addr))
    thread.start()
    # Dallsi proces co sbira data a aktualizuje je.
    clanky = asyncio.run(fetcher.load_all())
