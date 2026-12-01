# CAN Bus Sensor Network – STM32 Nodes and a PyQt5 Supervision GUI

*[Version française](README.fr.md)*

A small industrial-style network: several **STM32 NUCLEO-F103RB** boards, each with its own sensors, share a **CAN bus at 500 kbit/s**. A Linux PC reads every frame through **SocketCAN** and shows the values live in a **PyQt5** window, with an **OpenGL** cube that follows the orientation measured by the IMU. The GUI also sends commands back on the bus. Team project of the network and systems communication module (CRS) at ENIB, February to April 2024.

![CAN network](docs/img/can_network.png)

## The network

Each node runs the same base firmware (HAL drivers, CAN driver with an acceptance filter on up to four IDs) with one sensor block enabled at compile time in `main.c`.

| Node | Sensors / actuators | Frames sent | Frames received |
|---|---|---|---|
| IMU | MPU9250 accelerometer, gyroscope, magnetometer | `10`, `11`, `12`: roll φ, pitch θ, yaw ψ (× 10) | – |
| Light / distance | VL6180X time-of-flight and ambient light sensor | `19`: illuminance (lux), `20`: distance (mm) | `4`: switch between light and distance |
| Environment | pressure, humidity and temperature sensors (code not in this repository) | `21`, `22`, `23` (× 1000) | – |
| **Wind** | cup anemometer, Dynamixel XL430 motor | `0x18` (24): wind speed (km/h), `0x19` (25): motor started / stopped | `1`: motor on/off, `2`: motor speed, `3`: start threshold |

All frames use standard 11-bit identifiers and a 1-byte payload, or a big-endian integer for the scaled values.

## The wind node (firmware in this repository)

`firmware/rescapt/src/main.c` with `DYN_ANEMO` enabled:

1. **Wind speed.** The anemometer pulses clock **TIM1** directly (external clock on TI1, with an input filter against contact bounce). Every 500 ms the firmware resets the counter, waits, reads it and converts the count to km/h.
2. **CAN report.** The speed goes out in frame `0x18` every cycle.
3. **Motor control.** When the wind exceeds the start threshold, or when the GUI forces it, the **Dynamixel** servo runs in velocity mode at the speed chosen in the GUI and its LED lights up. Below the threshold it stops. Frame `0x19` reports each start and stop once, on the edge.
4. **Commands.** The CAN receive interrupt (`can_callback`) updates the motor state, the motor speed and the start threshold from frames `1`, `2` and `3`.

The Dynamixel is driven over a UART with the Dynamixel protocol 2.0 (packets with a CRC-16) (`dynamixel.c`): torque, operating mode, goal velocity, LED.

## The supervision GUI

`gui/can_gui.py` opens `can0` with **python-can** and polls it from a Qt timer:
- one LCD display per value, with the three IMU angles smoothed over the last three frames;
- a 3D cube (`gui/cubegl.py`, PyOpenGL in a `QGLWidget`) rotated by the IMU angles;
- buttons and input fields that send frames `1` to `4`: start the motor, set its speed (0–255), set the wind threshold (0–60 km/h), switch the light/distance sensor.

```bash
sudo ip link set can0 up type can bitrate 500000
pip install pyqt5 pyopengl numpy python-can
python gui/can_gui.py
```

## Repository layout

```
firmware/rescapt/     STM32CubeIDE project for the NUCLEO-F103RB
  src/main.c          node selection, wind node logic, CAN callback
  src/drv_can.c       CAN init, bit timing, acceptance filters, IRQ
  src/anemo.c         TIM1 configured as a pulse counter
  src/dynamixel.c     Dynamixel protocol 2.0 over UART
  src/mpu9250.c, src/vl6180x/   drivers used by the other nodes
gui/
  can_gui.py          PyQt5 supervision window
  cubegl.py           OpenGL cube widget
docs/make_figure.py   draws the network figure above
```

## Build

Import `firmware/rescapt` into STM32CubeIDE (*File > Import > Existing Projects into Workspace*), build, and flash a NUCLEO-F103RB fitted with a CAN transceiver. Select the node in the `#define` block at the top of `main.c`.

## Credits

ENIB CRS module, 2024. Team: Maël Madec, Youenn Lagadic, Malo Follain and Théo de Morais. The base firmware (HAL, CAN, I2C, SPI and UART drivers, sensor libraries) was provided by the ENIB teaching staff. The repository keeps the wind node firmware and the GUI; the other nodes ran the same base with their own sensor block, and their final code is not included. STMicroelectronics HAL and CMSIS keep their own licences.
