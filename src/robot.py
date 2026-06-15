# script.py
# TODO: Students must fix code smells, add type hints, and fix PEP 8 errors.
ROBO_SYS_GRAVITY = 9.81
ROBO_SYS_REVOLUTE_MULTIPLIER = 0.25
ROBO_SYS_PRISMATIC_MULTIPLIER = 1.2
ROBO_SYS_STATIC_FRICTION = 2.5
ROBO_SYS_FALLBACK_JOINT= 0.5
ROBO_SYS_CRITIAL_STATE = 50
ROBO_SYS_OVERVOLTAGE_BOOSTER = 1.1

def _stage_one_kinematics(joint_type, payload_kg):
    raw_torque = 0.0

    if joint_type == "Revolute":
        if payload_kg > 5.0:
            # High load torque adjustment with dynamic scaling multiplier
            raw_torque = (payload_kg * ROBO_SYS_GRAVITY * ROBO_SYS_REVOLUTE_MULTIPLIER) * 1.5
        else:
            raw_torque = payload_kg * ROBO_SYS_GRAVITY * ROBO_SYS_REVOLUTE_MULTIPLIER
        # Add baseline joint static friction compensation
        raw_torque = raw_torque + ROBO_SYS_STATIC_FRICTION
    elif joint_type == "Prismatic":
        if payload_kg > 10.0:
            # Heavy lifting linear actuator compensation
            raw_torque = (payload_kg * ROBO_SYS_GRAVITY) * ROBO_SYS_PRISMATIC_MULTIPLIER
        else:
            raw_torque = payload_kg * ROBO_SYS_GRAVITY
        # Add baseline linear rail friction compensation
        raw_torque=raw_torque + ROBO_SYS_STATIC_FRICTION
    else:
        # Default fallback joint mechanics
        raw_torque=payload_kg * ROBO_SYS_GRAVITY
        raw_torque= raw_torque + ROBO_SYS_FALLBACK_JOINT

    return raw_torque


def _stage_two_signal_overrides(raw_torque, override_signal):
    if override_signal == "EMERGENCY_BRAKE":
        raw_torque = raw_torque * 0.0
    elif override_signal == "SAFE_MODE":
        raw_torque = raw_torque * ROBO_SYS_FALLBACK_JOINT
        


def _stage_three_power_profile(raw_torque, battery_level):
    if raw_torque == 0.0:
        return 0.0

    if battery_level < 20:
        raw_torque = raw_torque * 0.8
        # Critical state side effect
        if raw_torque > ROBO_SYS_CRITIAL_STATE:
            print("CRITICAL: Battery low, throttling torque output!") # Smell: Side effect inside calculation
    else:
        if battery_level < ROBO_SYS_CRITIAL_STATE:
            raw_torque = raw_torque * 0.95
        else:
            # Overvoltage booster compensation
            raw_torque = raw_torque + ROBO_SYS_OVERVOLTAGE_BOOSTER

    return raw_torque

def calculate_actuator_torque(joint_type, payload_kg, current_velocity, override_signal, battery_level):
    raw_torque = _stage_one_kinematics(joint_type, payload_kg)
    raw_torque = _stage_two_signal_overrides(raw_torque, override_signal)
    raw_torque = _stage_three_power_profile(raw_torque, battery_level)
    return raw_torque

def log_telemetry(joint_type, payload_kg, current_velocity, override_signal, battery_level):
    # Smell: High Duplication (Code duplicated to pull values)
    t = calculate_actuator_torque(joint_type, payload_kg, current_velocity, override_signal, battery_level)
    print("--- ROBOT SUB SYSTEM TELEMETRY ---")
    print(f"Joint Type: {joint_type}")
    print(f"Current Payload: {payload_kg} kg")
    print(f"Target Torque Output: {t} Nm")
    print("---------------------------------")
    return t

