#!/bin/sh

nohup python3 /home/pi/victron_mqtt.py >> /var/log/VICTRON/main.log 2>&1 &
