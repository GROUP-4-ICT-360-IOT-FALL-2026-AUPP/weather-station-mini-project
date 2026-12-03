import asyncio
import micropython
from machine import Pin
import time

D0 = 16
D1 = 5
D2 = 4
D3 = 0
D4 = 2
D5 = 14
D6 = 12
D7 = 13
D8 = 15

MIN_PULSE_MS = 50
MAX_PULSE_MS = 5000

pulse_queue = asyncio.Queue(32)

hall_effect_pin = Pin(D2, Pin.IN)

def place_pulse():
    try:
        pulse_queue.put_nowait(time.time_ns())
    except asyncio.QueueFull:
        pass

def irq_handler(pin):
    try:
        micropython.schedule(place_pulse, pin)
    except RuntimeError:
            pass

async def logger():
    global pulse_count

    while True:
        #print("count:", pulse_count)
        while True:
            try:
                # Immediately check the queue without yielding/blocking
                item = pulse_queue.get_nowait()
                print("Processed:", item)
            except asyncio.QueueEmpty:
                # Nothing in the queue; do other work here
                break
        await asyncio.sleep_ms(100)

async def main():
    hall_effect_pin.irq(
        handler=irq_handler,
        trigger=Pin.IRQ_FALLING
    )

    await logger()

asyncio.run(main())
