import asyncio
from machine import Pin

count = 0

DEBOUNCE_PERIOD_MS = 20

input_pin = Pin(4, Pin.IN)
debounce_flag = asyncio.ThreadSafeFlag()


def irq_handler(pin):
    # Disable ONLY this GPIO interrupt.
    pin.irq(handler=None)

    # Notify the asyncio coroutine.
    debounce_flag.set()


async def debouncer():
    global count

    while True:
        await debounce_flag.wait()

        await asyncio.sleep_ms(DEBOUNCE_PERIOD_MS)

        value = input_pin.value()

        if not value:
            count += 1

        input_pin.irq(
            handler=irq_handler,
            trigger=Pin.IRQ_FALLING
        )

async def logger():
    while True:
        print("count:", count)
        await asyncio.sleep_ms(100)

async def main():
    input_pin.irq(
        handler=irq_handler,
        trigger=Pin.IRQ_FALLING
    )

    await asyncio.gather(
        logger(),
        debouncer()
    )

asyncio.run(main())
