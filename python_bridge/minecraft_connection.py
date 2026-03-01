import socket
import sys
import json
import launchpad_py as launchpad 

try:
    with open('config.json', 'r') as f:
        config = json.load(f)
except FileNotFoundError:
    print("Error: config.json not found. Using defaults.")
    config = {"host": "127.0.0.1", "port": 5005, "target_username": "Dev"}

HOST = config.get("host", "127.0.0.1")
PORT = config.get("port", 5005)
TARGET_USER = config.get("target_username", "Dev")

lp = launchpad.Launchpad()

try:
    listener = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    listener.bind((HOST, PORT))
    print(f"[*] Oyente UDP escuchando en {HOST}:{PORT}...")
    print("¡Puedes iniciar Minecraft!")

except OSError as e:
    print(f"Error: No se pudo enlazar al puerto {PORT}.")
    print("¿Ya hay otro script escuchando en ese puerto?")
    sys.exit()
except Exception as e:
    print(f"Error inesperado al iniciar: {e}")
    sys.exit()


def check_connection():
    connected = False
    if lp.Open(): 
        print("\nLaunchpad is connected.\n")
        connected = True
        return connected

    else:
        print("Launchpad connection failed.\nIs it plugged in?")
        return connected


# Constants from config
TARGET_USER = config.get("target_username", "Dev")
PROGRESS_LEDS_COUNT = config.get("progress_led_count", 8)
LED_ON_VALUE = config.get("led_color_xp", 44)
LED_LOW_HP_VALUE = config.get("led_color_low_hp", 3)
LED_OFF_VALUE = 0

# State Management
is_lp_connected = False
grid_8x8 = [0] * 64
side_bar = [0] * 8 # Side: XP progress
top_bar = [0] * 8  # Top: Hunger
last_yaw = 0
last_hp_ratio = 1.0
player_positions = {} # {name: (x, z)}

def update_launchpad():
    """Sends the current state to the Launchpad."""
    if not is_lp_connected:
        return
    # Combine 8x8 (64) + side_bar (8) + top_bar (8) = 80 total LEDs
    all_leds = grid_8x8 + side_bar + top_bar
    lp.LedCtrlRawRapid(all_leds)

def draw_visuals():
    """Redraws the entire 8x8 grid based on current state."""
    # 1. Clear Grid
    for i in range(64): grid_8x8[i] = 0
    
    # 2. Draw Health Matrix (Background/Center)
    draw_health_matrix(last_hp_ratio)
    
    # 3. Draw Radar (Nearby Players)
    if TARGET_USER in player_positions:
        p_x, p_z = player_positions[TARGET_USER]
        for name, (o_x, o_z) in player_positions.items():
            if name == TARGET_USER: continue
            rel_x = (o_x - p_x) // 5
            rel_z = (o_z - p_z) // 5
            grid_x = int(3.5 + rel_x)
            grid_z = int(3.5 + rel_z)
            if 0 <= grid_x < 8 and 0 <= grid_z < 8:
                grid_8x8[grid_z * 8 + grid_x] = 21 # Cyan for others

    # 4. Draw Compass (Perimeter)
    draw_compass(last_yaw)
    
    update_launchpad()

def draw_health_matrix(ratio):
    """Draws a central block representing health."""
    color = LED_ON_VALUE if ratio > 0.5 else LED_LOW_HP_VALUE
    if ratio > 0.1:
        size = 4 if ratio > 0.6 else 2
        offset = (8 - size) // 2
        for r in range(size):
            for c in range(size):
                grid_8x8[(offset + r) * 8 + (offset + c)] = color

def draw_compass(yaw):
    """Draws a dot on the perimeter indicating direction."""
    angle = (yaw + 180) % 360
    if angle < 45 or angle >= 315: grid_8x8[3] = 45 # N
    elif 45 <= angle < 135: grid_8x8[3 * 8 + 7] = 45 # E
    elif 135 <= angle < 225: grid_8x8[7 * 8 + 4] = 45 # S
    elif 225 <= angle < 315: grid_8x8[4 * 8 + 0] = 45 # W

lastProgress = -1

try:
    is_lp_connected = check_connection()
    while True:
        data, addr = listener.recvfrom(1024)
        message = data.decode('utf-8')
        
        try:
            tema, datos = message.split(':', 1)
            parts = datos.split(',')
            name = parts[0]

            if tema == "POS":
                x, z = int(parts[1]), int(parts[3])
                player_positions[name] = (x, z)
                if name == TARGET_USER and len(parts) > 4:
                    last_yaw = float(parts[4])
                draw_visuals()

            elif name == TARGET_USER:
                if tema == "XP":
                    progress = float(parts[2])
                    if progress != lastProgress:
                        slots = int(progress * 8)
                        side_bar = [0] * (8 - slots) + [LED_ON_VALUE] * slots
                        update_launchpad()
                        lastProgress = progress

                elif tema == "HEALTH":
                    last_hp_ratio = float(parts[1]) / float(parts[2])
                    draw_visuals()

                elif tema == "HUNGER":
                    # HUNGER:name,level,saturation
                    hunger = int(parts[1])
                    slots = int((hunger / 20) * 8)
                    top_bar = [22] * slots + [0] * (8 - slots) # Yellow for hunger
                    update_launchpad()

        except Exception as e:
            pass

except KeyboardInterrupt:
    print("\nCerrando el oyente...")
    listener.close()
