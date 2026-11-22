
# simulation.py

from config import DEFAULT_CONFIG
from transmitter import run_transmitter
from channel import run_channel
from receiver import run_receiver
from performance import calculate_ber


def run_simulation(config=None):

    if config is None:
        config = DEFAULT_CONFIG

    config.validate()

    # 1. Transmitter
    tx_output = run_transmitter(config)

    # 2. Channel
    channel_output = run_channel(
        tx_output["tx_signal"],
        config
    )

    # 3. Receiver
    rx_output = run_receiver(
        channel_output,
        tx_output,
        config
    )

    # 4. Performance
    performance_output = calculate_ber(
        tx_output["tx_bits"],
        rx_output["rx_bits"]
    )

    return {
        "transmitter": tx_output,
        "channel": channel_output,
        "receiver": rx_output,
        "performance": performance_output
    }


if __name__ == "__main__":

    results = run_simulation()

    print("Simulation completed successfully!")

    print(
        "BER:",
        results["performance"]["ber"]
    )

    print(
        "Number of errors:",
        results["performance"]["num_errors"]
    )
