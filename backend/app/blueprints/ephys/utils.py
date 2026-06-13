from braingeneers.analysis import SpikeData
import numpy as np
import pandas as pd
import braingeneers.utils.smart_open_braingeneers as smart_open
import zipfile
import io
import concurrent.futures

def read_phy_files(path: str, fs=20000.0):
    """
    :param path: a s3 or local path to a zip of phy files.
    :return: SpikeData class with a list of spike time lists and neuron_data.
            neuron_data = {0: neuron_dict, 1: config_dict}
            neuron_dict = {"new_cluster_id": {"channel": c, "position": (x, y),
                            "amplitudes": [a0, a1, an], "template": [t0, t1, tn],
                            "neighbor_channels": [c0, c1, cn],
                            "neighbor_positions": [(x0, y0), (x1, y1), (xn,yn)],
                            "neighbor_templates": [[t00, t01, t0n], [tn0, tn1, tnn]}}
            config_dict = {chn: pos}
    """
    assert path[-3:] == 'zip', 'Only zip files supported!'
    with smart_open.open(path, 'rb') as f0:
        f = io.BytesIO(f0.read())

        with zipfile.ZipFile(f, 'r') as f_zip:
            assert 'params.py' in f_zip.namelist(), "Wrong spike sorting output."
            with io.TextIOWrapper(f_zip.open('params.py'), encoding='utf-8') as params:
                for line in params:
                    if "sample_rate" in line:
                        fs = float(line.split()[-1])
            clusters = np.load(f_zip.open('spike_clusters.npy')).squeeze()
            templates = np.load(f_zip.open('templates.npy'))  # (cluster_id, samples, channel_id)
            channels = np.load(f_zip.open('channel_map.npy')).squeeze()
            templates_w = np.load(f_zip.open('templates.npy'))
            wmi = np.load(f_zip.open('whitening_mat_inv.npy'))
            spike_templates = np.load(f_zip.open('spike_templates.npy')).squeeze()
            spike_times = np.load(f_zip.open('spike_times.npy')).squeeze() / fs * 1e3  # in ms
            positions = np.load(f_zip.open('channel_positions.npy'))
            amplitudes = np.load(f_zip.open("amplitudes.npy")).squeeze()
            if 'cluster_info.tsv' in f_zip.namelist():
                cluster_info = pd.read_csv(f_zip.open('cluster_info.tsv'), sep='\t')
                cluster_id = np.array(cluster_info['cluster_id'])
                # select clusters using curation label, remove units labeled as "noise"
                # find the best channel by amplitude
                labeled_clusters = cluster_id[cluster_info['group'] != "noise"]
            else:
                labeled_clusters = np.unique(clusters)

    df = pd.DataFrame({"clusters": clusters, "spikeTimes": spike_times, "amplitudes": amplitudes})
    cluster_agg = df.groupby("clusters").agg({"spikeTimes": lambda x: list(x),
                                              "amplitudes": lambda x: list(x)})
    cluster_agg = cluster_agg[cluster_agg.index.isin(labeled_clusters)]

    cls_temp = dict(zip(clusters, spike_templates))
    neuron_dict = dict.fromkeys(np.arange(len(labeled_clusters)), None)

    # un-whitten the templates before finding the best channel
    templates = np.dot(templates_w, wmi)

    neuron_attributes = []
    for i in range(len(labeled_clusters)):
        c = labeled_clusters[i]
        temp = templates[cls_temp[c]]
        amp = np.max(temp, axis=0) - np.min(temp, axis=0)
        sorted_idx = [ind for _, ind in sorted(zip(amp, np.arange(len(amp))))]
        nbgh_chan_idx = sorted_idx[::-1][:12]
        nbgh_temps = temp.transpose()[sorted_idx]
        best_chan_temp = nbgh_temps[0]
        nbgh_channels = channels[nbgh_chan_idx]
        nbgh_postions = [tuple(positions[idx]) for idx in nbgh_chan_idx]
        best_channel = nbgh_channels[0]
        best_position = nbgh_postions[0]
        # neighbor_templates = dict(zip(nbgh_postions, nbgh_temps))
        cls_amp = cluster_agg["amplitudes"][c]
        neuron_dict[i] = {"cluster_id": c, "channel": best_channel, "position": best_position,
                          "amplitudes": cls_amp, "template": best_chan_temp,
                          "neighbor_channels": nbgh_channels, "neighbor_positions": nbgh_postions,
                          "neighbor_templates": nbgh_temps}
    config_dict = dict(zip(channels, positions))
    neuron_data = {0: neuron_dict}
    metadata = {0: config_dict}
    spikedata = SpikeData(list(cluster_agg["spikeTimes"]),
                          neuron_data=neuron_data,
                          metadata=metadata)
    
    #print(neuron_dict[0])
    return spikedata

# # Example usage
# data = read_phy_files("/home/ella/Downloads/Trace_20240621_13_37_18_20247_day69_dorsal_e14_phy (1).zip")


# start_time = time.time()
# read_phy_files("/home/ella/Downloads/Trace_20240621_13_37_18_20247_day69_dorsal_e14_phy (1).zip")
# end_time = time.time()
# processing_time = end_time - start_time
# print(f"Processing time: {processing_time} seconds")

def to_dict(spikedata):
    return {
    'metadata': {int(key): value.tolist() if isinstance(value, np.ndarray) else value for key, value in spikedata.metadata[0].items()},
    # 'neuron_dict': {
    #     i: {
    #         'cluster_id': data['cluster_id'],
    #         'channel': data['channel'].tolist() if isinstance(data['channel'], np.ndarray) else data['channel'],
    #         'position': list(data['position']) if isinstance(data['position'], tuple) else data['position'],
    #         'amplitudes': [v for v in data['amplitudes']] if isinstance(data['amplitudes'], list) else data['amplitudes'],
    #         'template': data['template'].tolist() if isinstance(data['template'], np.ndarray) else data['template'],
    #         'neighbor_channels': data['neighbor_channels'].tolist() if isinstance(data['neighbor_channels'], np.ndarray) else data['neighbor_channels'],
    #         'neighbor_positions': [list(pos) if isinstance(pos, tuple) else pos for pos in data['neighbor_positions']],
    #         'neighbor_templates': data['neighbor_templates'].tolist() if isinstance(data['neighbor_templates'], np.ndarray) else data['neighbor_templates']
    #     } for i, data in spikedata.neuron_data[0].items()
    # },
    'train': [times.tolist() for times in spikedata.train],
    'neuron_attributes': [
        {
            'cluster_id': attr.cluster_id,
            'channel': attr.channel.tolist() if isinstance(attr.channel, np.ndarray) else attr.channel,
            'position': attr.position,
            'amplitudes': attr.amplitudes,
            'template': attr.template.tolist(),
            'templates': [t.tolist() for t in attr.templates],
            'label': attr.label,
            'neighbor_channels': attr.neighbor_channels.tolist(),
            'neighbor_positions': attr.neighbor_positions,
            'neighbor_templates': [t.tolist() for t in attr.neighbor_templates]
        } for attr in spikedata.neuron_attributes
    ],
    'raw_time': spikedata.raw_time.tolist() if isinstance(spikedata.raw_time, np.ndarray) else spikedata.raw_time
    }

            #'neuron_data': {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in self._neuron_data.items()},
        #'metadata': self.metadata,
        #'raw_data': self.raw_data.tolist() if self.raw_data is not None else None,