import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import '../styles/main.css';
import { fetchDataEphys } from '../utils/fetchEphys';
import Plot from 'react-plotly.js';

const EphysPage = () => {
    const [plotData, setPlotData] = useState(null);
    const [isDataLoaded, setIsDataLoaded] = useState(false);

    const handleFetchData = async () => {
        console.log('Fetching data started...');
        try {
            const ephysData = await fetchDataEphys();
            setPlotData(ephysData);
            setIsDataLoaded(true);
            console.log('Fetching data finished.');
        } catch (error) {
            console.error('Error fetching data:', error);
        }
    };

    useEffect(() => {
        if (isDataLoaded && plotData) {
            plotGraph(plotData);
        }
    }, [isDataLoaded, plotData]);

    const plotGraph = (data) => {
        console.log('Spike times data:', data[0]);

        const spike_times = data;
        let traces = [];
        let y = 0;

        spike_times.forEach((vv) => {
            traces.push({
                x: vv,
                y: Array(vv.length).fill(y),
                mode: 'markers',
                marker: {
                    symbol: 'line-ns-open',
                    size: 3,
                    color: 'black',
                    opacity: 0.7
                },
                showlegend: false,
                type: 'scattergl'
            });
            y += 1;
        });

        return (
            <Plot
                data={traces}
                layout={{
                    title: 'Raster Plot',
                    xaxis: {
                        title: 'Time'
                    },
                    yaxis: {
                        title: 'Neuron'
                    }
                }}
                useResizeHandler
                style={{ width: '100%', height: '100%' }}
            />
        );
    };

    return (
        <Layout title='Initialization' content='Initialization'>
            <div className='txt-body'>
                <h1>Ephys Page</h1>
                <hr />
            </div>
            <button
                className='btn btn-secondary mt-2'
                onClick={handleFetchData}
            >
                Plot graphs
            </button>
            {isDataLoaded && (
                <div style={{ width: '100%', height: '500px' }}>
                    {plotGraph(plotData)}
                </div>
            )}
        </Layout>
    );
};

export default EphysPage;
