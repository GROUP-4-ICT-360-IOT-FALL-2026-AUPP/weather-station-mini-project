import asyncio
import micropython
from machine import Pin

D0 = 16
D1 = 5
D2 = 4
D3 = 0
D4 = 2
D5 = 14
D6 = 12
D7 = 13
D8 = 15

micropython.alloc_emergency_exception_buf(100)

pulse_count = 0

hall_effect_pin = Pin(D2, Pin.IN)

def irq_handler(pin):
    global pulse_count
    pulse_count += 1

async def logger():
    global pulse_count

    while True:
        print("count:", pulse_count)
        await asyncio.sleep_ms(100)

async def main():
    hall_effect_pin.irq(
        handler=irq_handler,
        trigger=Pin.IRQ_FALLING
    )

    await logger()

asyncio.run(main())
