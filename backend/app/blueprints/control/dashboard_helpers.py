from braingeneers.iot import messaging
import uuid, time
from datetime import datetime
import pytz
from pytz import timezone, utc 
import json

import re

# Function to create the uuid


ROOT_TOPIC = "telemetry"
logging_token = "log" #for message logging job container to parse and write to csv 
mb = messaging.MessageBroker("dashboard-" + str(uuid.uuid4())) 

# Function to create the uuid
def create_uuid(experiment_type, experiment_name):
    date_str = datetime.now().strftime('%Y-%m-%d')
    return f"{date_str}-{experiment_type}-{experiment_name}"

# Get current time for webpage clock 
# def update_time(n):
#     # Get the current time in UTC
#     time_now = datetime.now().strftime('%H:%M:%S')
#     return f"Current Time: {time_now}"

def check_uuid_format(uuid_string):
    pattern = r'^\d{4}-\d{2}-\d{2}-[efi]+-([\w-]+)$'
    return bool(re.match(pattern, uuid_string))

def generate_topic(uuid, device, cmnd="", message_type=""):
    return f'{ROOT_TOPIC}/{uuid}/{logging_token}/{device}/{cmnd}/{message_type}'

def send_message(uuid, teammates, message, cmnd="", message_type=""):
    if teammates == None or teammates == []:
        topic = f'{ROOT_TOPIC}/{uuid}/{logging_token}/{cmnd}/{message_type}'
        mb.publish_message(topic, message)

    for device in teammates:
        topic = generate_topic(uuid, device, cmnd, message_type)
        mb.publish_message(topic, message)

# Commands
def start(uuid, teammates):
    print(teammates)
    for device in teammates:
        topic = generate_topic("NONE", device, cmnd="START", message_type="REQUEST")
        message = {"COMMAND": "START-REQUEST", "UUID": uuid, "TEAMMATES": [item for item in teammates if item != device]}
        mb.publish_message(topic, message)

def end(uuid, device):
    print(device)
    message = {"COMMAND": "END-REQUEST"}
    send_message(uuid, device, message, cmnd="END", message_type="REQUEST")

def ping(uuid, device):
    message = {"COMMAND": "PING-REQUEST"}
    send_message(uuid, device, message, cmnd="PING", message_type="REQUEST")

def status(uuid, device):
    message = {"COMMAND": "STATUS-REQUEST"}
    send_message(uuid, device, message, cmnd="STATUS", message_type="REQUEST")

def pause(uuid, device, seconds):
    message = {"COMMAND": "PAUSE-REQUEST", "SECONDS": seconds, "FROM": "dashboard"}
    send_message(uuid, device, message, cmnd="PAUSE", message_type="REQUEST")

def resume(uuid, device):
    message = {"COMMAND": "RESUME-REQUEST", "FROM": "dashboard"}
    send_message(uuid, device, message, cmnd="RESUME", message_type="REQUEST")

def stop(uuid, device):
    message = {"COMMAND": "STOP-REQUEST", "FROM": "dashboard"}
    send_message(uuid, device, message, cmnd="STOP", message_type="REQUEST")

def sched_clear(uuid, teammates, tag):
    message = {"COMMAND": "SCHEDULE-REQUEST", "TYPE": "CLEAR", "TAG": tag, "FROM": "dashboard"}
    send_message(uuid, teammates, message, cmnd="SCHEDULE", message_type="REQUEST")

def sched_add(uuid, teammates, interval, schdule_time, at, command_value, run_once_value):
    message = {
            "COMMAND": "SCHEDULE-REQUEST",
            "TYPE": "ADD", 
            interval: schdule_time,
            "AT": at,
            "DO": command_value,
            "FROM": "dashboard"
        }
    if run_once_value:
            message["FLAGS"] = "ONCE"
    send_message(uuid, teammates, message, cmnd="SCHEDULE", message_type="REQUEST")

def command(uuid, teammates, command_value):
    cmnd, message_type = command_value["COMMAND"].split("-")
    send_message(uuid, teammates, command_value, cmnd, message_type)
