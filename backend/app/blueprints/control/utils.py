from .dashboard_helpers import *
from .devices_config import *

def form_command_value(device, chip_id, s3_link=None, selected_type=None, selected_side=None, duration=1, action=None, volume=None):
    command_value = {}  # Initialize an empty dictionary
    print(device)
    print(action)

    if device[0] == 'dorothy' or device[0] == 'ada' or device[0] == 'barbara':
        command_value = {
            "COMMAND": "RECORD-REQUEST",
            "CHIP_ID": chip_id,
            "MINUTES": duration,
            "FROM": "dashboard"
        }
    elif device[0] == 'zambezi-cam':
        command_value = {
            "COMMAND": "PICTURE-REQUEST",
            "TYPE": ([selected_type]),
            "CHIP_ID": chip_id,
            "INDEX": selected_side.upper(),
            "FROM": "dashboard"
        }
    elif device[0] == 'dorothy-cam' or device[0] == 'rio-cam':
        command_value = {
            "COMMAND": "PICTURE-REQUEST",
            "CHIP_ID": [chip_id],
            "FROM": "dashboard"
        }
    elif device[0] == 'zambezi' or device[0] == 'nile':
        if action == 'aspirate':
            command_value = {
                "COMMAND": "ASPIRATE-REQUEST",
                "VOL": volume,
                "WELL_ID": chip_id
            }
        elif action == 'dispense':
            command_value = {
                "COMMAND": "DISPENSE-REQUEST",
                "VOL": volume,
                "WELL_ID": chip_id
            }
        elif action == 'feed':
            command_value = {
                "COMMAND": "FEED-REQUEST",
                "VOL": volume,
                "WELL_ID": chip_id
            }
        # elif action == 'servo':
        #     command_value = {
        #         "COMMAND": "SERVO-REQUEST",
        #         "SET_POSITION": ["OPENED", "CLOSED"],
        #         "WELL_ID": chip_id,
        #     }
        else:
            raise ValueError(f"Unsupported action for device type: {device}")
    else:
        raise ValueError(f"Unsupported device type: {device}")
    
    print(command_value)
    return command_value

def schedule(uuid, device, days, hours, minutes, seconds, command_value, flag):
    if days != "0":
        interval = "EVERY_X_DAYS"
        hours = str(hours).zfill(2)
        minutes =  str(minutes).zfill(2)
        sched_add(uuid, device, interval, days, f"{hours}:{minutes}", command_value, flag)

    elif hours != "0":
        interval = "EVERY_X_HOURS"
        minutes =  str(minutes).zfill(2)
        sched_add(uuid, device, interval, hours, f":{minutes}", command_value, flag)

    elif minutes != "0":
        interval = "EVERY_X_MINUTES"
        sched_add(uuid, device, interval, minutes, "", command_value, flag)

    elif seconds != "0":
        interval = "EVERY_X_SECONDS"
        seconds =  str(seconds).zfill(2)
        sched_add(uuid, device, interval, seconds, "", command_value, flag)

    else:
        print("error")

def experiment_type(uuid):
    if "-f-" in uuid:
        return "fluidics"
    elif "-efi-" in uuid:
        return "integrated"
    else:
        return "integrated" 