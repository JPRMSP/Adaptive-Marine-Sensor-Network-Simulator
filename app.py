import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import time
import random

st.set_page_config(page_title="Marine Sensor Network Simulator", layout="wide")

st.title("🌊 Adaptive Marine Sensor Network Simulator")
st.caption("RF • Wired • Acoustic | Energy-Aware | Physics-Based")

network_type = st.sidebar.selectbox(
    "Network Type",
    ["RF Sensor Network", "Cabled Sensor Network", "Acoustic Sensor Network"]
)

application_mode = st.sidebar.selectbox(
    "Application Mode",
    ["Environmental Monitoring", "Surveillance"]
)

num_nodes = st.sidebar.slider("Number of Nodes", 5, 40, 15)
depth = st.sidebar.slider("Average Water Depth (m)", 10, 500, 100)
simulation_time = st.sidebar.slider("Simulation Duration (seconds)", 5, 40, 15)

area = 100
nodes = np.random.rand(num_nodes, 2) * area
energy = np.ones(num_nodes) * 100
alive = np.ones(num_nodes, dtype=bool)

def acoustic_speed(depth):
    return 1500 + 0.017 * depth

def propagation_delay(distance):
    if network_type == "Acoustic Sensor Network":
        return distance / acoustic_speed(depth)
    elif network_type == "RF Sensor Network":
        return distance / 3e8
    else:
        return distance / 2e8

def energy_loss(distance):
    base = 0.02 if application_mode == "Surveillance" else 0.01
    if network_type == "Acoustic Sensor Network":
        return distance * base * 5
    elif network_type == "RF Sensor Network":
        return distance * base
    else:
        return distance * base * 0.3

def packet_loss_probability(distance):
    factor = 0.002 if network_type == "Cabled Sensor Network" else 0.01
    return min(0.9, distance * factor)

network_plot = st.empty()
stats_box = st.empty()

successful_packets = 0
lost_packets = 0

for t in range(simulation_time):
    plt.figure(figsize=(6,6))
    for i in range(num_nodes):
        if alive[i]:
            plt.scatter(nodes[i,0], nodes[i,1], c='blue')
        else:
            plt.scatter(nodes[i,0], nodes[i,1], c='red')

    for i in range(num_nodes - 1):
        if not alive[i] or not alive[i+1]:
            continue

        dist = np.linalg.norm(nodes[i] - nodes[i+1])
        delay = propagation_delay(dist)
        loss_energy = energy_loss(dist)

        if random.random() < packet_loss_probability(dist):
            lost_packets += 1
            continue

        successful_packets += 1
        energy[i] -= loss_energy
        energy[i+1] -= loss_energy

        if energy[i] <= 0:
            alive[i] = False
        if energy[i+1] <= 0:
            alive[i+1] = False

        plt.plot(
            [nodes[i,0], nodes[i+1,0]],
            [nodes[i,1], nodes[i+1,1]],
            'green'
        )

    plt.title(f"{network_type} | Time {t+1}s")
    plt.xlim(0, area)
    plt.ylim(0, area)
    plt.grid(True)

    network_plot.pyplot(plt)
    plt.close()

    stats_box.metric("Successful Packets", successful_packets)
    stats_box.metric("Lost Packets", lost_packets)

    time.sleep(1)

st.success("Simulation Completed")
