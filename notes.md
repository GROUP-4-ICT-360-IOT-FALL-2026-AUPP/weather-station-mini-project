# Choosing resistor values 

## Voltage Divider

KVL states:

$$
V = V_1 + V_2
$$

We measure $V_2$, and we want to know $V$

$$
V = \frac{V_2 R_1}{R_2} + V_2
$$


$$
V = \left(\frac{R_1}{R_2} + 1)V_2
$$

the idea is that $V_2$ is capped based on the logic level of the MCU's ADC.


In our case, we need:

$$
V_2 \leq 3.3 V
$$

If we also place the constraint that $V \leq V_{bat}$, then we can solve for the valid range for the ratio $K = \frac{R_1}{R_2}$.

A graphical method to determine this $K$ value can be used using [this Desmos graph](https://www.desmos.com/calculator/sagrdbpkkw).

### Determining K experimentally

So want to determine the actual value of $K = \frac{R_1}{R_2}$ but let's say that we can't measure it directly. If we have a trusted multimeter, we can then determine the $K$ value directly.

What we have so far is that we measured that $V_r = 1.837 V$, and we know that $V = 3.32V$, so solving for $K$:

$$
\frac{V}{V_r} - 1 = K = \frac{3.32}{1.837} - 1 = 0.8073
$$

> [!NOTE]
> idk why but it doesn't follow it linearly (it's close, but error starts to grow)

## Voltage Divider for battery readings

So because our battery is directly connected to the ESP32 breakout board, we should only supply a voltage of around 6V and below (one lithium ion cell is good)

Using a 1 to 1 voltage divider should be good (almost the best resolution).

## Voltage dividier for photoresistor

In our case, we want to estimate the resistance of the photoresistor, and then try to categorize the brightness into:

- high brightness (afternoon sunshine)
- brightness (sunshine)
- medium brightness (sunset)
- low brightness (cloudy weather)
- very low brightness (night)

So let's start with estimating resistance. We start with a lowerbound that says that $R_p \geq R_{min}$

We want to choose $R$, as a value of our voltage divider. We measure $V_o$, and $V$ is going to be the voltage coming out of the MCU.

$$
V = I R + V_o
$$

$$
V_o = I R_p
$$

$$
V = \frac{R_p}{R} V_o + V_o
$$

We want to determine how $R_p$ changes as $V_o$ changes

$$
R_p = (\frac{V}{V_o} - 1) R
$$

So it's a weird non-linear relationship. We need to determine $R$ so that we get the desired ranges.

From our measurements:

- very close to the desk lamp: 150 ohms
- fairly close to the bulb: 1K ohms
- at the distance from the desk from the bulb: 3k
- normal room: 150k
- in shade: 1.5M ohms
- dark room: 3M ohms
- complete darkness: 100M ohms

I think selecting a resistor of $67K\Ohm$ should provide decent range.

# Concurrency on micropython

So we'll use micropython's builtin asyncio implementation, which uses a coorperative scheduler (so we'll need to be extremely disciplined to make sure that the coroutine must yield, and also must be as non-blocking as possible).

The boilerplate looks something like:

```python
import asyncio
import machine

led = machine.Pin(25, machine.Pin.OUT)

async def blink_led(delay_ms):
    while True:
        led.toggle()
        await asyncio.sleep_ms(delay_ms) 

async def read_sensor():
    while True:
        print("Reading sensor data...")
        await asyncio.sleep(2) 

async def main():
    task1 = asyncio.create_task(blink_led(500))
    task2 = asyncio.create_task(read_sensor())
    while True:
        await asyncio.sleep(1)

asyncio.run(main())
```

Alternatively, we can do:

```python
async def main():
    await asyncio.gather(
        oled_task(oled),
        mqtt_task(),
        temperature_task(),
        humidity_task()
    )

asyncio.run(main())
```

Given that the tasks are all `async` functions.

# Reading from sensors

Repositories are stored [here](https://github.com/micropython/micropython-lib/tree/master/micropython/drivers).

## I2C

Our I2C sensors include:

- bmp280 
- oled

We can find some libraries this here:

- [oled driver](https://github.com/micropython/micropython-lib/tree/master/micropython/drivers/display/ssd1306)

## UART

- PMS7003

Not sure how to talk to the air quality sensor, so we're going to need to think about that

## DHT

micropython already has a built in DHT11 library

## ADC

that's also fine, DHT11 has analog library. This covers:

- photoresistor
- battery voltage reading
- rain sensor
- hall effect sensor

# PMS7003 protocol

So let's start by connecting it to a usb to ttl converter.

Doing:

```
tio -b 9600 /dev/ttyUSB0
```

gives, gibberish.

Well, the protocol can be found [here](https://download.kamami.pl/p564008-PMS7003%20series%20data%20manua_English_V2.5.pdf)

So essentially, we do a read 32 bytes, however, we read sequentially (not read n bytes, just in case of alignment)
- we read first 2 bytes and check that it's `0x42` and `0x4d`
- if yes, then we just read everything else
- now once we get to the checksum, if the checksum fails, return a None

# Anemometer design and parameters

Since we don't know anything about anemometer design, we'll just use a pre-existing design and use their parameters.

- [design of anemometer](https://www.gotronic.fr/pj2-fiche-technique-anemometre-analogique-4042.pdf)

If we have wind speed $v_s$ and angular frequency $f$ (in SI units), it says that:

$$
v_s = 1.75 f
$$

So if $T_p$ is the pulse length for 120 deg, then:

$$
f = \frac{1}{T_p \times 3}
$$

if we specify a timeout of $5s$, this means that we can't measure wind speed below:

$$
v_s < 1.75 \times \frac{1}{5 \times 3} 
$$

or 

$$
v_s < 0.11 m/s
$$

Which I guess is fine

# Hall effect sensor voltage divider:

- 3.46:6.57


# Debouncing

## Simple debouncing

The idea is that we have an ISR. Let's say that we only care about falling edges. Let's say that the noisy period lasts less than $N$ time.

What we have is that the ISR calls:

```python
count = 0
hall_effect_pin = Pin(4, Pin.IN)

debounce_flag = asyncio.ThreadSafeFlag()

def irq_handler(pin):
    try:
        # for our particular use case, we only have one stuff that requires interrupts, so this is just for convenience
        machine.disable_irq()
        # from here on out, we trust that debounce we re-enable the interrupt
        micropython.schedule(debounce, pin)
    except RuntimeError:
        machine.enable_irq()

def debounce():
  debounce_flag.set()

async def anemometer_task():
    global count
    while True:
        await debounce_flag.wait()
        await asyncio.sleep_ms(50)
        value = hall_effect_pin.value()
        # since we only care about falling edges, if the stabilization value is still 1, we discard it
        # so we only care about when the stabilization value is 0
        if not value:
          count += 1
        machine.enable_irq()

def place_pulse():
    pulse_queue.put_nowait(time.time_ns())

hall_effect_pin.irq(
    handler=irq_handler,
    trigger=Pin.IRQ_FALLING
)
```

Debounce 

Anemometer debouncing logic:

ok so basically, i need to debounce digitally. here's what i have in mind:

- we have an ISR that just interrupts every change, and then stores either rising or fallling edge in some kind of queue (with the timestamp)
- we have a main co-routine that runs periodically, and then takes out all of the data inside of the queue
- the co-routine then interprets it as such (suppose that we only care about falling edge):

Average angular frequency

Let's say that:

- every revolution, we get 3 counts
- let's say that $T$ is the time elapsed
- let's say that we get $n$ counts

The averaged angular frequency is then:

$$
f = \frac{n}{3 T}
$$
