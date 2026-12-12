import asyncio
import ssl
import time
from collections import Counter

HOST = "127.0.0.1"
PORT = 1965

CLIENTS = 5000
CONCURRENCY = 500
TIMEOUT = 20

context = ssl.create_default_context()
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE


async def client(number, semaphore):
    async with semaphore:
        writer = None

        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(HOST, PORT, ssl=context), timeout=TIMEOUT
            )

            writer.write(b"gemini://localhost/\r\n")
            await writer.drain()

            response = await asyncio.wait_for(reader.read(4096), timeout=TIMEOUT)

            if not response:
                return "EMPTY: EOF without response"

            text = response.decode("utf-8", errors="replace")
            header = text.split("\r\n", 1)[0]

            if header.startswith("20 text/gemini"):
                return "OK: Valid Gemini response"

            if header.startswith(("10 ", "11 ")):
                return f"OK: Gemini input response ({header})"

            if header.startswith(("30 ", "31 ")):
                return f"OK: Gemini redirect ({header})"

            if header.startswith(("40 ", "41 ", "42 ", "43 ", "44 ")):
                return f"OK: Gemini temporary error ({header})"

            if header.startswith(("50 ", "51 ", "52 ", "53 ", "59 ")):
                return f"OK: Gemini permanent error ({header})"

            return f"INVALID: {header[:100]}"

        except asyncio.TimeoutError:
            return "ERROR: Timeout"

        except ConnectionResetError as e:
            return f"ERROR: ConnectionResetError: {e}"

        except ssl.SSLError as e:
            return f"ERROR: TLS: {e}"

        except OSError as e:
            return f"ERROR: OS: {type(e).__name__}: {e}"

        except Exception as e:
            return f"ERROR: {type(e).__name__}: {e}"

        finally:
            if writer is not None:
                writer.close()
                try:
                    await writer.wait_closed()
                except Exception:
                    print(f"Exception {Exception}")


async def main():
    semaphore = asyncio.Semaphore(CONCURRENCY)

    print(f"Starting stress test: {CLIENTS} clients")
    print(f"Concurrency: {CONCURRENCY}")
    print(f"Timeout: {TIMEOUT}s")

    start = time.perf_counter()

    results = await asyncio.gather(*(client(i, semaphore) for i in range(CLIENTS)))

    elapsed = time.perf_counter() - start
    counts = Counter(results)

    ok = sum(count for result, count in counts.items() if result.startswith("OK:"))

    empty = sum(
        count for result, count in counts.items() if result.startswith("EMPTY:")
    )

    invalid = sum(
        count for result, count in counts.items() if result.startswith("INVALID:")
    )

    errors = CLIENTS - ok - empty - invalid

    print("\n========== RESULTS ==========")
    print(f"Total:       {CLIENTS}")
    print(f"Valid:       {ok} ({ok / CLIENTS * 100:.1f}%)")
    print(f"Empty:       {empty}")
    print(f"Invalid:     {invalid}")
    print(f"Errors:      {errors}")
    print(f"Elapsed:     {elapsed:.2f}s")
    print(f"Requests/s:  {CLIENTS / elapsed:.2f}")

    print("\n========== BREAKDOWN ==========")

    for result, count in counts.most_common():
        print(f"{count:6}x  {result}")


if __name__ == "__main__":
    asyncio.run(main())
