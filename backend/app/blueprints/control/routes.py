from flask import Blueprint, render_template, jsonify, request, send_file
from flask import Flask, stream_with_context, Response
from braingeneers.iot import messaging

from braingeneers.utils import smart_open_braingeneers as smart_open
from braingeneers.utils import common_utils

from .dashboard_helpers import *
from .devices_config import *
from .utils import *

import zipfile
import io
import copy

control = Blueprint('control', __name__)

selected_devices = []

@control.route('/getDevices', methods=['GET'])
def get_dropdown_data():
    online_devices_other = mb.list_devices_by_type("Other")
    online_devices_autoculture = mb.list_devices_by_type("Autoculture")
    online_devices = online_devices_other + online_devices_autoculture
    options = [d['label'] for d in online_devices]
    print("Online devices: ", online_devices)

    return jsonify({"success": True})

# this is to run EPHYS outputs. Temporary test (working)
# @control.route('/dinolite/picture', methods=['POST'])
# def dinolite_picture():
#     # aws --endpoint https://s3-west.nrp-nautilus.io s3 cp s3://braingeneers/ephys/2024-06-21-e-cady-sakura-dorsal-ventral/derived/kilosort2/Trace_20240621_13_37_18_20247_day69_dorsal_e14_phy.zip .
#     s3_url = "s3://braingeneers/ephys/2024-06-21-e-cady-sakura-dorsal-ventral/derived/kilosort2/Trace_20240621_13_37_18_20247_day69_dorsal_e14_phy.zip"

#     try:

#         # Read the file from S3 into memory
#         start_time = time.time()
#         memory_file = io.BytesIO()
#         with smart_open.open(s3_url, 'rb') as f:
#             memory_file.write(f.read())
#         memory_file.seek(0)

#         end_time = time.time()
#         elapsed_time = end_time - start_time
#         print(f"Time taken to execute the method: {elapsed_time:.2f} seconds")

#         # Send the file as a response
#         return send_file(memory_file, as_attachment=True, download_name='Trace_20240621_13_37_18_20247_day69_dorsal_e14_phy.zip', mimetype='application/zip')

#     except Exception as e:
#         print(f"Error: {e}")
#         return jsonify({"success": False, "error": str(e)}), 500

@control.route('/sendAction', methods=['POST'])
def send_device_action():
    print("i am gere")
    data = request.json
    action = data.get("action")
    uuid = data.get("uuid")
    seconds = data.get("seconds")
    #print("Seconds:", seconds)
    device = [data.get("device")]

    if action == "start":
        start(uuid, device)
    if action == "end":
        end(uuid, device)
    if action == 'ping':
        ping(uuid, device)
    if action == 'status':
        status(uuid, device)
    if action == 'pause':
        if seconds == "": seconds = 0
        pause(uuid, device, seconds)
    if action == 'resume':
        resume(uuid, device)
  
    #command
    if action == 'command':
        command_value = "" #POPULATE THIS
        command(uuid, device, command_value)

    if action == 'stop':       
        stop(uuid, device)

    if action == 'add':
        interval = ""
        schedule_time = ""
        at = ""
        run_once_value = ""
        sched_add(uuid, device, 
                  interval, schedule_time, at, command_value, run_once_value)

    if action == 'clear':
        tag = ""
        sched_clear(uuid, device, tag)

    return jsonify({"uuid": uuid, "device": device, "action": action})

# KATE: selected devices will be updated whenever the user selects or unselects ANY device. 
# If a selection (or unselected happens), the front end will reach this endpoint, and the following
# method will save ALL the CURRENT selected devices in "selected_deviced." Maybe you want this var to be global and check this regularly, too.
@control.route('/updateSelectedDevices', methods=['POST'])
def update_selected_devices():
    data = request.json
    # use selected_devices as a global var (or the way you prefer)
    selected_devices = data.get("selectedDevices")
    print(selected_devices)
    return jsonify({"success": True})

#Get device states 
@control.route('/showStates', methods=['GET'])
def update_device_states():

    def generate():
        device_states_prev = {}
        device_states_now = {}
        
        selected_devices_debug = ["dorothy", "dorothy-cam", "zambezi", "zambezi-cam", "barbara", "ada",  "rio-cam", "nile"]
        while True:
            device_states_now = {device: mb.get_device_state(device_name=device) for device in selected_devices_debug}

            if device_states_prev != device_states_now:
                #print("Device states changed")
                device_states_prev = copy.deepcopy(device_states_now)
                yield f"data: {json.dumps(device_states_now)}\n\n"

            time.sleep(1)

    return Response(generate(), content_type='text/event-stream')

@control.route('/scheduleRemoval', methods=['POST'])
def schedule_removal():
    data = request.json
    uuid = data.get("uuid")
    device = [data.get("device")]
    selected_indices = data.get("selectedIndices")
    
    for tag in selected_indices:
        print(str(tag))
        sched_clear(uuid, device, str(tag))

    return jsonify({"uuid": uuid, "device": device, "selected_indices": selected_indices})

@control.route('/dinolite/picture', methods=['POST'])
def dinoline_picture_request():

    data = request.json
    chip_id = data.get("chipId")
    uuid = data.get("uuid")
    device = [data.get("device")]

    command_value = {   
                    "COMMAND": "PICTURE-REQUEST",
                    "CHIP_ID": [chip_id],
                    "FROM": "dashboard" 
                    }

    command(uuid, device, command_value)
    return jsonify({"uuid": uuid, "chip_id": chip_id, "device": device})

@control.route('/zambeziCam/picture', methods=['POST'])
def zambeziCam_picture_request():

    data = request.json
    uuid = data.get("uuid")
    chip_id = data.get("chipId")
    selected_side = data.get("selectedSide")
    selected_type = data.get("selectedType")
    device = [data.get("device")]

    command_value = {   
                    "COMMAND": "PICTURE-REQUEST",
                    "TYPE": ([selected_type]),
                    "CHIP_ID": chip_id,
                    "INDEX": selected_side.upper(),
                    "FROM": "dashboard" 
                    }
    print((command_value))


    command(uuid, device, command_value)
    return jsonify({"uuid": uuid, "side": selected_side, "request_type": selected_type, "device": device, "chip_id" : chip_id})

@control.route('/rioCam/picture', methods=['POST'])
def rioCam_picture_request():

    data = request.json
    chip_ids = data.get("chipId")
    uuid = data.get("uuid")
    device = [data.get("device")]
    action = [data.get("action")]

    if isinstance(chip_ids, list):
        filtered_chip_ids = [chip_id for chip_id in chip_ids if '?' not in chip_id]
    else:
        filtered_chip_ids = [chip_ids] if '?' not in chip_ids else []

    responses = []
    for chip_id in filtered_chip_ids:
        command_value = {
            "COMMAND": "PICTURE-REQUEST",
            "WELL_ID": chip_id,
            "FROM": "dashboard"
        }
        print(command_value)
        command_result = command(uuid, device, command_value)
        responses.append({
            "uuid": uuid,
            "chip_id": chip_id,
            "device": device,
            "result": command_result
        })

    return jsonify(responses)

#s3://braingeneers/fluidics/2023-09-16-efi-m/output-rio-cam/images/123456/2024_04_11_T140109_rio-cam.jpg
@control.route('/rio_cam/load_images', methods=['POST'])
def rio_cam_load_images():
    data = request.json
    uuid = data.get("uuid")
    device = [data.get("device")]

    if not uuid:
        return jsonify({"success": False, "error": "uuid is required"}), 400

    folder = f's3://braingeneers/{experiment_type(uuid)}/{uuid}/output-rio-cam/images'
    print(folder)

    try:
        files = common_utils.file_list(folder)
        print(f"Files: {files}")
        print(f"Total files: {len(files)}")
        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, mode='w', compression=zipfile.ZIP_DEFLATED) as zf:
            for file in files:
                image_name = file[0]
                if image_name.endswith('.jpg') or image_name.endswith('.jpeg'):
                    full_path = f'{folder}/{image_name}'  # Ensure path is correctly concatenated
                    print(f"Adding to zip: {full_path}")
                    with smart_open.open(full_path, 'rb') as f:
                        zf.writestr(image_name, f.read())

        memory_file.seek(0)
        return send_file(memory_file, as_attachment=True, download_name='images.zip', mimetype='application/zip')

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

    # try:
    #     files = common_utils.file_list(folder)
    #     print(f"Files: {files}")
    #     memory_file = io.BytesIO()
    #     with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
            
    #         for file in files:
    #             image_path = file[0]
    #             if image_path.endswith('.jpg') or image_path.endswith('.jpeg'):
    #                 full_name = f'{folder}/{image_path}'
    #                 print(f"Single: {full_name}")
    #                 with smart_open.open(image_path, 'rb') as f:
    #                     zf.writestr(image_path.split('/')[-1], f.read())

    #     memory_file.seek(0)
    #     return send_file(memory_file, attachment_filename='images.zip', as_attachment=True)

    # except Exception as e:
    #     return jsonify({"success": False, "error": str(e)}), 500
    # try:
    #     if not chip_id:
    #         chip_id = "no_chipid"
    #     if not uuid:
    #         return jsonify({"success": False, "error": "uuid is required"}), 400
            
    #     folder = f's3://braingeneers/integrated/{uuid}/output-rio-cam/images/{chip_id}/'

    #     files = common_utils.file_list(folder)
    #     print(f"Files: {files}")
    #     images = [file[0] for file in files if file[0].endswith('.jpg') or file[0].endswith('.jpeg')]
    #     print(f"Images: {images}")

    #     if not images:
    #         return jsonify({"success": False, "error": "No images found{folder}"}), 404

    #     # Return the list of image URLs
    #     return jsonify({"success": True, "images": images}), 200

    # except Exception as e:
    #     return jsonify({"success": False, "error": f"An unexpected error occurred: {str(e)}"}), 500



@control.route('/dorothy/request', methods=['POST'])
def dorothy_request():

    data = request.json
    uuid = data.get("uuid")
    record = data.get("record")
    swap = data.get("swap")
    chip_id = data.get("chipId")
    duration = data.get("duration")
    config = data.get("config")
    device = [data.get("device")]

    if record == True:
        command_value = {   
                        "COMMAND": "RECORD-REQUEST",
                        "CHIP_ID": chip_id,
                        "MINUTES": duration,
                        "FROM": "dashboard" 
                        }
        command(uuid, device, command_value)
    elif swap == True:
        command_value = {   
                "COMMAND": "SWAP-REQUEST",
                "CHIP_ID": chip_id,
                "CONFIG": config,
                "FROM": "dashboard" 
                }
        command(uuid, device, command_value)

    return jsonify({"uuid": uuid, "device": device, "record": record, "swap": swap, "chipId": chip_id, "duration": duration, "config": config})

@control.route('/zambezi/sendAction', methods=['POST'])
def send_zambezi_action():
    data = request.json
    chip_id = data.get("chipId")
    action = data.get("action")
    volume = data.get("volume")
    device = [data.get("device")]
    uuid = data.get("uuid")

    command_value = form_command_value(device, chip_id, action=action, volume=volume)
    command(uuid, device, command_value)
    
    return jsonify({"action": action})

@control.route('/nile/schedule', methods=['POST'])
@control.route('/nile/sendAction', methods=['POST'])
def send_or_schedule_nile_action():
    data = request.json
    chip_ids = data.get("chipId", [])
    action = data.get("action")
    volume = data.get("volume")
    device = [data.get("device")]
    uuid = data.get("uuid")

    days = data.get("days", 0)
    hours = data.get("hours", 0)
    minutes = data.get("minutes", 0)
    seconds = data.get("seconds", 0)
    flag = data.get("flag", None)

    # Collect all group identifiers that start or end with '?'
    group_active = {chip_id for chip_id in chip_ids if chip_id.endswith('?') or chip_id.startswith('?')}
    if "??" in chip_ids:
        filtered_chip_ids = ["??"]
    else:
        filtered_chip_ids = []
        for chip_id in chip_ids:
            if chip_id in group_active:
                filtered_chip_ids.append(chip_id)
            # If it's an individual identifier, check if its group or any column group is active
            elif not any(
                (chip_id.startswith(group[:-1]) or (chip_id[1:] == group[1:] and group.startswith('?')))
                for group in group_active if group != '??'
            ):
                filtered_chip_ids.append(chip_id)
    print("filtered_chip_ids:", filtered_chip_ids)

    responses = []
    # for chip_id in filtered_chip_ids:
    command_value = form_command_value(device, filtered_chip_ids, action=action, volume=volume)
    print(form_command_value)
    if request.path.endswith('sendAction'):
        command_result = command(uuid, device, command_value)
        responses.append({
            "chip_id": filtered_chip_ids,
            "result": command_result
        })
    else:
        command_result = schedule(uuid, device, days, hours, minutes, seconds, command_value, flag)
        responses.append({
            "chip_id": filtered_chip_ids,
            "result": command_result
        })

    return jsonify(responses)

@control.route('/zambezi/config', methods=['POST'])
def zambezi_config():
    data = request.json
    device = [data.get("device")]
    chip_id = data.get("chipId")
    config = data.get("config")
    uuid = data.get("uuid")

    command_value = {
        "COMMAND": "WELL-REQUEST",
        "CHIP_ID": chip_id,
        "INDEX": config.get("index").upper(),
        "MEDIA": config.get("media"),
        "IN_PORT": config.get("inPort"),
        "OUT_PORT": config.get("outPort"),
        "EXHAUST_PORT": config.get("exhaustPort"),
        "SPEED": config.get("speed"),
        "IN_VOL_UL": config.get("inVolUl"),
        "OUT_VOL_UL": config.get("outVolUl"),
        "DISP_PORT": config.get("dispPort"),
        "ASPIR_PORT": config.get("aspirPort")
    }
    print(command_value)

    command(uuid, device, command_value)
    
    return jsonify({"uuid": uuid, "device": device, "chip_id": chip_id, "config": config})
    #return jsonify({"action": True})

@control.route('/nile/servo_request', methods=['POST'])
def servo_request():
    data = request.json
    print(data)
    chip_id = data.get("chipId")
    volume = data.get("volume")
    dispenseState = data.get("dispenseState")
    aspirateState = data.get("aspirateState")
    device = [data.get("device")]
    uuid = data.get("uuid")

    command_value = {
        "COMMAND": "SERVO-REQUEST",
        "SET_POSITION": (dispenseState, aspirateState),
        "WELL_ID": chip_id
    }
    command_result = command(uuid, device, command_value)
    print(command_value)

    return jsonify(command_result)

@control.route('/nile/purge_request', methods=['POST'])
def purge_request():
    data = request.json
    print(data)
    dispenseStatePurge = data.get("dispenseStatePurge")
    aspirateStatePurge = data.get("aspirateStatePurge")
    device = [data.get("device")]
    uuid = data.get("uuid")

    command_value = {
        "COMMAND": "SERVO-REQUEST",
        "SET_POSITION": (dispenseStatePurge, aspirateStatePurge),
        "WELL_ID": ["PURGE"]
    }
    command_result = command(uuid, device, command_value)
    print(command_result)

    return jsonify(command_result)

@control.route('/dinolite/add_pair', methods=['POST'])
def dinoline_add_pair():
    data = request.json
    uuid = data.get("uuid")
    device = [data.get("device")]
    chip =  data.get("chip")
    index = data.get("index")


    command_value = {
        "COMMAND": "ADD-REQUEST",
        "PAIRS": { chip : index },
        "FROM": "dashboard"
    }
    print(command_value)
    command(uuid, device, command_value)

    return jsonify({"uuid": uuid, "index": index, "chip_id": chip })


@control.route('/dinolite/schedule', methods=['POST'])
def dinoline_schedule():
    data = request.json
    uuid = data.get("uuid")
    device = [data.get("device")]
    chip_id = data.get("chipId")
    action =  data.get("action")
    days = data.get("days")
    hours = data.get("hours")
    minutes = data.get("minutes")
    seconds = data.get("seconds")
    flag = data.get("flag")

    command_value = form_command_value(device, chip_id)
    schedule(uuid, device, days, hours, minutes, seconds, command_value, flag)

    return jsonify({"uuid": uuid, "device": device, "chip_id": chip_id, "action": action, "days": days, "hours": hours, "minutes": minutes, "seconds": seconds})

@control.route('/dorothy/schedule', methods=['POST'])
def dorothy_schedule():
    data = request.json
    uuid = data.get("uuid")
    device = [data.get("device")]
    chip_id = data.get("chipId")
    duration = data.get("duration")
    days = data.get("days")
    hours = data.get("hours")
    minutes = data.get("minutes")
    seconds = data.get("seconds")
    flag = data.get("flag")

    action =  data.get("action")

    command_value = form_command_value(device, chip_id, duration=duration)
    schedule(uuid, device, days, hours, minutes, seconds, command_value, flag)
    
    return jsonify({"uuid": uuid, "device": device, "chip_id": chip_id, "action": action, "duration":duration, "days": days, "hours": hours, "minutes": minutes, "seconds": seconds})

@control.route('/zambeziCam/schedule', methods=['POST'])
def zambeziCam_schedule():
    data = request.json
    uuid = data.get("uuid")
    device = [data.get("device")]
    chip_id = data.get("chipId")

    action =  data.get("action")
    days = data.get("days")
    hours = data.get("hours")
    minutes = data.get("minutes")
    seconds = data.get("seconds")
    flag = data.get("flag")

    selected_side = data.get("selectedSide")
    selected_type = data.get("selectedType")
    
    command_value = form_command_value(device, chip_id, selected_type=selected_type, selected_side=selected_side)
    schedule(uuid, device, days, hours, minutes, seconds, command_value, flag)

    return jsonify({"uuid": uuid, "device": device, "chip_id": chip_id, "action": action, "selected_side": selected_side, "selected_type": selected_type})

@control.route('/zambezi/schedule', methods=['POST'])
def zambezi_schedule():
    data = request.json
    uuid = data.get("uuid")
    device = [data.get("device")]
    chip_id = data.get("chipId")

    days = data.get("days")
    hours = data.get("hours")
    minutes = data.get("minutes")
    seconds = data.get("seconds")
    flag = data.get("flag")

    action =  data.get("action")
    volume = data.get("volume")
    
    print(data)
    command_value = form_command_value(device, chip_id, action=action, volume=volume)
    schedule(uuid, device, days, hours, minutes, seconds, command_value, flag)

    return jsonify({"uuid": uuid, "device": device, "chip_id": chip_id, "action": action, "volume": volume})



#@control.route('/chip_id_and_dinolite_relation', methods=['GET'])
    #this returns the existing chip_id and dinolite relation, so then we can ADD or REMOVE