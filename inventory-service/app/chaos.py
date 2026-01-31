CRASH_MODE = False

def set_crash(v: bool):
    global CRASH_MODE
    CRASH_MODE = v

def check_crash():
    if CRASH_MODE:
        # simulación de "servicio caído"
        raise RuntimeError("Inventory crashed (simulated)")
