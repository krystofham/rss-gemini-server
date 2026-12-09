import asyncio
from types import NoneType
import parser
import socket
import ssl
import threading

import fetcher

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.minimum_version = ssl.TLSVersion.TLSv1_2
context.load_cert_chain(
    certfile="cert.pem",
    keyfile="key.pem"
)

s = socket.socket()
port = 1965
s.bind(("", port))
s.listen(5)
print("Listening")
clanky = asyncio.run(fetcher.load_all())


async def handle_client(c, addr):
    print("Got connection from", addr)
    tls_client: ssl.SSLSocket | None = None
    try:
        tls_client = context.wrap_socket(
            c,
            server_side=True
        )
        clanky_str: str = "".join(parser.parse(clanky))
        data = tls_client.recv(1024)
        try:
            await fetcher.load_all(url=data.decode())
        except OSError:
            await fetcher.load_all()
        header:str = "20 text/gemini\r\n"
        sending:str = header + clanky_str
        tls_client.send(sending.encode("utf-8"))
    except ssl.SSLError as e:
        print(f"SSL mistake from {addr}: {e}")

    except Exception as e:
        print(f"Client mistake {addr}: {e}")
    finally:
        try:
            if type(tls_client) != NoneType:
                tls_client.close()
        except OSError:
            pass
def NOTASYNC_handle_client(c, addr):
    asyncio.run(handle_client(c, addr))
async def handle_new_clanky():
    global clanky
    clanky = await fetcher.load_all()
    await asyncio.sleep(30 * 60)
def NOT_ASYNC_handle_new_clanky():
    asyncio.run(handle_new_clanky())
sync = threading.Thread(target=NOT_ASYNC_handle_new_clanky)
sync.start()
while True:
    c, addr = s.accept()
    print("Got connection from", addr)
    thread = threading.Thread(target=NOTASYNC_handle_client, args=(c, addr))
    thread.start()
