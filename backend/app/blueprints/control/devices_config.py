dorothy = {
    "type": "MaxWell",
    "info": "MaxWell MaxOne electrophysiology recording system",
    "message": {
        "RECORD": {"CHIP_ID": "", "MINUTES": ""},
        "SWAP": {"CHIP_ID": "", "CONFIG": ""}
    }
}

zambezi_cam = {
    "type": "Autoculture-Camera",
    "info": "Camera taking pictures of media collection reserviours in the refrigerator",
    "message": {
        "PICTURE": {
            "TYPE": ("pH", "volume"),
            "CHIP_ID": "",
            "INDEX": ("RIGHT", "LEFT")
        }
    }
}

rio_cam = {
    "type": "24-Wells-Camera",
    "info": "Camera taking pictures of 24 wells",
    "message": {
        "PICTURE": {
            "CHIP_ID": "",
        }
    }
}

dorothy_cam = {
    "type": "MaxWell-Camera",
    "info": "Camera fleet taking pictures of MaxWell chips in the incubator",
    "message": [
        { "ADD": { "PAIRS": { "CHIP_ID_1": "CAM_INDEX_1", "CHIP_ID_2": "CAM_INDEX_2"}}},
        { "PICTURE": {"CHIP_ID":  ["CHIP_ID_1", "CHIP_ID_2"], "FROM": "dashboard"}}
    ]
}

zambezi = {
    "type": "Autoculture",
    "info": "Automated feeding pump",
    "message": [
        {"WELL": {
            "CHIP_ID": "", 
            "INDEX": ("RIGHT", "LEFT"), 
            "WELL_PARAMS": [], 
            "MEDIA": "Ry5", 
            "IN_PORT": 1, 
            "OUT_PORT": 6, 
            "EXHAUST_PORT": 5, 
            "SPEED": 13, 
            "IN_VOL_UL": 140, 
            "OUT_VOL_UL": 250, 
            "DISP_PORT": ("1", "2"), 
            "ASPIR_PORT": ("1", "2")
        }},
        {"FEED": {"CHIP_ID": "", "INDEX": ("RIGHT", "LEFT")}},
        {"DISPENSE": {"VOL": "",  "CHIP_ID": "", "INDEX": ("RIGHT", "LEFT")}},
        {"ASPIRATE": {"VOL": "",  "CHIP_ID": "", "INDEX": ("RIGHT", "LEFT")}},
        {"PULL": {"NUM": "", "CHIP_ID": "", "INDEX": ("RIGHT", "LEFT")}}
    ]
}
device_states = {
        "zambezi" : 
        {
            "STATE": "READY",
            "uuid": "0000-00-00-efi-testing",
            "TEAMMATES": [],
            "SCHEDULE": [],
            "PAUSE_UNTIL": "never",
            "WHO_PAUSED": None,
            "EXEC_JOB": None,
            "EXEC_UNTIL": "never",
        },
        "dorothy" : 
        {
            "STATE": "READY",
            "uuid": "0000-00-00-efi-testing",
            "TEAMMATES": [],
            "SCHEDULE": [],
            "PAUSE_UNTIL": "never",
            "WHO_PAUSED": None,
            "EXEC_JOB": None,
            "EXEC_UNTIL": "never",
            "CHIP": "19945",
            "CONFIG": "/home/mxwbio/configs/19945-9-16.cfg"
        }
    }

