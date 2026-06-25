import time
import board
import adafruit_dht
import RPi.GPIO as GPIO
from RPLCD.i2c import CharLCD

# ---------------- DHT11 ----------------
dht = adafruit_dht.DHT11(board.D4)

# ---------------- LCD ----------------
lcd = CharLCD('PCF8574', 0x27)

# ---------------- GPIO ----------------
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

MQ6_PIN = 18
PIR_PIN = 17

RELAY_PIN = 27
BUZZER_PIN = 22

TRIG = 23
ECHO = 24

GPIO.setup(MQ6_PIN, GPIO.IN)
GPIO.setup(PIR_PIN, GPIO.IN)

GPIO.setup(RELAY_PIN, GPIO.OUT)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

GPIO.output(RELAY_PIN, False)
GPIO.output(BUZZER_PIN, False)

# ---------------- Ultrasonic Function ----------------
def get_distance():

    GPIO.output(TRIG, False)
    time.sleep(0.05)

    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    timeout = time.time() + 0.1

    while GPIO.input(ECHO) == 0:
        pulse_start = time.time()
        if time.time() > timeout:
            return 0

    timeout = time.time() + 0.1

    while GPIO.input(ECHO) == 1:
        pulse_end = time.time()
        if time.time() > timeout:
            return 0

    duration = pulse_end - pulse_start
    distance = duration * 17150

    return round(distance, 2)

# ---------------- Main Loop ----------------
try:

    while True:

        # DHT11 Reading
        try:
            temperature = dht.temperature
            humidity = dht.humidity

            if temperature is None or humidity is None:
                continue

        except RuntimeError:
            continue

        except Exception as e:
            print("DHT Error:", e)
            continue

        # MQ6
        gas = GPIO.input(MQ6_PIN)

        # PIR
        motion = GPIO.input(PIR_PIN)

        # Ultrasonic
        distance = get_distance()

        # Gas Status
        if gas == 0:
            gas_status = "ALARM"
        else:
            gas_status = "SAFE"

        # Relay Logic
        relay = False

        if temperature > 35:
            relay = True

        if gas == 0:
            relay = True

        GPIO.output(RELAY_PIN, relay)

        # Buzzer Logic
        GPIO.output(BUZZER_PIN, gas == 0)

        # LCD Display
        lcd.clear()

        lcd.write_string(
            f"T:{temperature}C H:{humidity}%"
        )

        lcd.crlf()

        lcd.write_string(
            f"G:{gas_status} D:{int(distance)}"
        )

        # Terminal Output
        print("\n========================")
        print("Temperature :", temperature, "C")
        print("Humidity    :", humidity, "%")
        print("Gas         :", gas_status)
        print("Motion      :", "YES" if motion else "NO")
        print("Distance    :", distance, "cm")
        print("Relay       :", "ON" if relay else "OFF")
        print("========================")

        time.sleep(2)

except KeyboardInterrupt:

    print("\nProgram Stopped")

finally:

    lcd.clear()

    try:
        dht.exit()
    except:
        pass

    GPIO.cleanup()
