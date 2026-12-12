import asyncio
import parser
import socket
import ssl
import threading
from concurrent.futures import ThreadPoolExecutor
from parser import url_is_http
from types import NoneType

import fetcher

MAX_WORKERS = 8
MAX_PENDING = 64
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.minimum_version = ssl.TLSVersion.TLSv1_2
context.load_cert_chain(certfile="cert.pem", keyfile="key.pem")

s = socket.socket()
port = 1965
s.bind(("", port))
s.listen(128)
print("Listening")
clanky = asyncio.run(fetcher.load_all())

executor = ThreadPoolExecutor(max_workers=MAX_WORKERS, thread_name_prefix="client")
slots = threading.BoundedSemaphore(MAX_WORKERS + MAX_PENDING)


async def handle_client(c, addr):
    print("Got connection from", addr)
    tls_client: ssl.SSLSocket | None = None
    try:
        tls_client = context.wrap_socket(
            c,
            server_side=True,
        )
        clanky_str: str = "".join(parser.parse(clanky))
        data = tls_client.recv(1024)
        try:
            if url_is_http(data.decode()):
                await fetcher.load_all(url=data.decode())
        except OSError:
            await fetcher.load_all()
        header: str = "20 text/gemini\r\n"
        sending: str = header + clanky_str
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
    try:
        asyncio.run(handle_client(c, addr))
    finally:
        slots.release()


async def handle_new_clanky():
    global clanky
    clanky = await fetcher.load_all()
    await asyncio.sleep(30 * 60)


def NOT_ASYNC_handle_new_clanky():
    asyncio.run(asyncio.wait_for(handle_new_clanky(), timeout=30.0))


sync = threading.Thread(target=NOT_ASYNC_handle_new_clanky)
sync.start()
while True:
    c, addr = s.accept()
    c.settimeout(5)
    if not slots.acquire(timeout=10):
        c.close()
        continue
    print("Got connection from", addr)
    try:
        executor.submit(NOTASYNC_handle_client, c, addr)
    except Exception:
        slots.release()
        c.close()
