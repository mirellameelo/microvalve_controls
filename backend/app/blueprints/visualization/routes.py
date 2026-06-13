from flask import Blueprint, render_template, jsonify, request, Response
from braingeneers.utils import smart_open_braingeneers as smart_open
from braingeneers.utils import common_utils
import csv
import logging

visualization = Blueprint('visualization', __name__)

@visualization.route('/')
def index():
    return render_template('index.html')

@visualization.route('/getLogData', methods=['GET'])
def get_log_data():
    try:
        device_id = request.args.get('device_id')
        uuid = request.args.get('uuid')

        if not device_id:
            return jsonify({"success": False, "error": "device_id is required"}), 400

        if not uuid:
            return jsonify({"success": False, "error": "uuid is required"}), 400
        
        log_name = f'{device_id}_volume.log'
        name = f's3://braingeneers/integrated/{uuid}/fluidics/original/logs/{log_name}'
        try:
            with smart_open.open(name) as f:
                log_reader = csv.reader(f)
                data = list(log_reader)
                return jsonify({"success": True, "data": data})
        except Exception as e:
            print(f"Exception type: {type(e)}")
            print(f"Exception args: {e.args}")
            return jsonify({"success": False, "error": f"Failed to read from S3: {str(e)}"})
    except Exception as e:
        return jsonify({"success": False, "error": f"An unexpected error occurred: {str(e)}"}), 500
    
@visualization.route('/getChipId', methods=['GET'])
def get_id_names():
    try:
        uuid = request.args.get('uuid')

        if not uuid:
            return jsonify({"success": False, "error": "uuid is required"}), 400

        folder = f's3://braingeneers/integrated/{uuid}/fluidics/original/logs/'
        print(folder)

        files = common_utils.file_list(folder)
        print(files)

        chip_ids = [
            file[0].split('/')[-1].replace('_volume.log', '')
            for file in files
            if file[0].endswith('_volume.log')
        ]

        
        logging.debug(f"chip_ids: {chip_ids}")
        return jsonify({"success": True, "data": chip_ids}), 200

    except Exception as e:
        return jsonify({"success": False, "error": f"An unexpected error occurred: {str(e)}"}), 500
    
@visualization.route('/getImage', methods=['GET'])
def get_image_data():
    try:
        device_id = request.args.get('device_id')
        uuid = request.args.get('uuid')
        file_path = request.args.get('image_name')
        pos = file_path.find("./")

# Extract the substring after "./" using slicing
        if pos != -1:
            image_name = file_path[pos+2:]
        else:
            image_name = file_path

        if not device_id:
            return jsonify({"success": False, "error": "device_id is required"}), 400

        if not uuid:
            return jsonify({"success": False, "error": "uuid is required"}), 400
        #timestamp = convert_timestamp_format(timestamp)
        #image_name = f'{timestamp}_zambezi-cam-f-344-e-45-.jpg'

        #aws --endpoint https://s3-west.nrp-nautilus.io s3 sync s3://braingeneers/integrated/2023-09-07-efi-mouse-2plex-official/output-fluid/images/20174/volume .
        name = f's3://braingeneers/integrated/{uuid}/output-fluid/images/{device_id}/volume/{image_name}'
        try:
            with smart_open.open(name, 'rb') as f:
                image_data = f.read()
            return Response(image_data, content_type='image/jpeg')

        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    except Exception as e:
        return jsonify({"success": False, "error": f"An unexpected error occurred: {str(e)}"}), 500
    
def convert_timestamp_format(timestamp):
    date, time = timestamp.split(" ")

    date_part = date.replace("-", "_")
    
    time_part = time.replace(":", "")
    
    # Combine into a T-code
    time = f"{date_part}_T{time_part}"
    print(time)
    logging.debug(f"Converted time: {time}")

    
    return time