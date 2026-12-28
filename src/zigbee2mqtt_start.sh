#!/bin/sh

nohup python3 /home/pi/zigbee2mqtt.py >> /var/log/zigbee2mqtt/main.log 2>&1 &
