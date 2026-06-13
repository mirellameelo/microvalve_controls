from flask import Blueprint, jsonify
import io
import numpy as np
import zipfile
from braingeneers.utils import smart_open_braingeneers as smart_open
from .utils import read_phy_files

ephys = Blueprint('ephys', __name__)

@ephys.route('/plot_graph', methods=['GET'])
def plot_graph():
    try:
        spikedata = read_phy_files("/home/ella/Downloads/Trace_20240621_13_37_18_20247_day69_dorsal_e14_phy (1).zip")
        spikedata_dict = spikedata.to_dict()
        print(spikedata_dict["train"][0])
        return jsonify({"success": True, "data": spikedata_dict})

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

#"metadata" after converting to dict:
# 986: array([1330. , 1837.5]), 987: array([2292.5, 1942.5]), 988: array([1400. , 1347.5]), 990: array([1697.5, 1802.5]), 991: array([2292.5, 1960. ]), 993: array([1890. ,   17.5]), 994: array([1715., 1925.]), 995: array([2275. , 2047.5])}}
# before converting to dict:
#  979: array([2240. , 2012.5]), 980: array([1592.5,  245. ]), 981: array([1855. ,   17.5]), 982: array([1347.5, 1890. ]), 983: array([2240. , 2082.5]), 985: array([2135.,  140.]), 986: array([1330. , 1837.5]), 987: array([2292.5, 1942.5]), 988: array([1400. , 1347.5]), 990: array([1697.5, 1802.5]), 991: array([2292.5, 1960. ]), 993: array([1890. ,   17.5]), 994: array([1715., 1925.]), 995: array([2275. , 2047.5])}}