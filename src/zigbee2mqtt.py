
from time import sleep
import time
import ssl
import json
import os
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from paho.mqtt.client import Client
import paho.mqtt.client as mqtt

# Connection data VICTRON
broker_address_victron = "mqtt86.victronenergy.com"
portal_id = "c0619ab29498"
username_victron = "slademla@gmail.com"
#password_victron = "Sm621130?"
password_victron = "pipera123456*"

# Connection parameters mymqtt
#broker_address_mymqtt = "nassynology.ddns.net"
broker_address_mymqtt = "192.168.1.10"
username_mymqtt = "pi"
password_mymqtt = "slademla"

# Topics
#------------------------------------------------
topic_victron_relay_state = "N/c0619ab29498/multi/0/Relay/0/State"
topic_zigbee2mqtt_zasuvka1_set = "zigbee2mqtt/Zasuvka1/set"
topic_zigbee2mqtt_zasuvka2_set = "zigbee2mqtt/Zasuvka2/set"

# Prepare topic list for selective keepalive.
topics = []
payload = json.dumps(topics)

# Prepare topic list for subscription to VICTRON mqtt topics
QOS = 0
MQTT_TOPIC = [
(topic_victron_relay_state, QOS),
]
MYMQTT_TOPIC = [
(topic_zigbee2mqtt_zasuvka1_set, QOS),
(topic_zigbee2mqtt_zasuvka2_set, QOS),
]
# Global variables
state = 0.0

# Define keepalive with topics
def KeepAlive():
    client_victron.publish("R/c0619ab29498/keepalive",payload)
    log.info("Victron KeepAlive sent with payload\n%s", payload)

def connect_client_victron():
    while True:
        log.info("Trying to connect to VICTRON")
        result = client_victron.connect(broker_address_victron, port=8883)
        if result == 0:
            log.info("Succesfully connected to VICTRON.")
            return
        sleep(1)

#Victron connections
def on_connect_victron(client, userdata, flags, rc):
    if rc==0:
        log.info("connected to victron ok")
        errorcode = client.subscribe(MQTT_TOPIC)
        log.info("Subscription result: %s", errorcode)
        log.info("subscribed.")
    else:
        log.info("connect to victron not ok!\nrc=%s", rc)
    log.info("=====================\n")

def on_disconnect_victron(client, userdata, rc):
    log.info("disconnected from VICTRON. \nrc=%s", rc)
    connect_client_victron()

#mymqtt connections
def connect_client_mymqtt():
    while True:
        log.info("Trying to connect to my mqtt")
        result = client_mymqtt.connect(broker_address_mymqtt)
        if result == 0:
            log.info("Succesfully connected to mymqqt.")
            return
        sleep(1)

def on_connect_mymqtt (client, userdata, flags, rc):
    if rc==0:
        log.info("connected to client_mymqtt ok")
        errorcode = client.subscribe(MYMQTT_TOPIC)
        log.info("Subscription result: %s", errorcode)
        log.info("subscribed.")
    else:
        log.info("connect to mymqtt not ok!\nrc=%s", rc)
        log.info("=====================\n")

def on_disconnect_mymqtt(client, userdata, rc):
    log.info("disconnected from mymqtt. \nrc=%s", rc)
    connect_client_mymqtt()

# On mesage from mymqtt
def on_message_mymqtt(client, userdata, message):
    log.info("Mymqtt topic: %s", message.topic)
#    value = json.loads(message.payload.decode("utf-8")) #How to get a value from json"
    log.info("Value: %s", message.payload)
#    if val["value"] == None :
#        log.warn("Incomming message from topic %s contains no value %s. Skipping its processing", message.topic, val)
#        return
#    if message.topic == topic_multi_relay_state :
#        value = val["value"]
#        payload = json.dumps({"value": value})
#        client_victron.publish(topic_victron_relay_state_write, payload)
#        log.info("On message Relay state  = %s", payload )

# On mesage from VICTRON
def on_message_victron(client, userdata, message):
    global pvv,battery_voltage, battery_current, battery_power, inverter_current
    global pv1_voltage, pv1_power, pv2_voltage, pv2_power, jk_bms_current,state
#    log.info("Topic: %s", message.topic)
    val = json.loads(message.payload.decode("utf-8")) #How to get a value from json"
    if val["value"] == None :
        log.warn("Incomming message from topic %s contains no value %s. Skipping its processing", message.topic, val)
        return
# Multi RS relay  topics
    if message.topic == topic_victron_relay_state :
        value = val["value"]
        log.info("Relay state = %s", '{:.0f}'.format(value))
        if value == 0 :
            v = "OFF"
        else :
            v = "ON"
        log.info("Topic %s set to %s", topic_zigbee2mqtt_zasuvka1_set, v)
        client_mymqtt.publish(topic_zigbee2mqtt_zasuvka1_set, v)
        log.info("Topic %s set to %s", topic_zigbee2mqtt_zasuvka2_set, v)
        client_mymqtt.publish(topic_zigbee2mqtt_zasuvka2_set, v)


def on_log_victron(client, userdata, level, buff):
    log.info("Victron: Level is %s",level)
    log.info(buff)

def on_log_mymqtt(client, userdata, level, buff):
    log.info("MyMqtt: Level is %s",level)
    log.info(buff)

# Configure logging
log_file_name = "/var/log/zigbee2mqtt/main.log"
log = logging.getLogger("Rotating Log")
log.setLevel(logging.INFO)
# create logging formatter
logFormatter = logging.Formatter(fmt='%(asctime)s - %(levelname)s - %(message)s')

# add a rotating handler
handler = RotatingFileHandler(log_file_name, maxBytes=10240000, backupCount=10)
handler.setFormatter(logFormatter)
log.addHandler(handler)

# Prepare Victro client
client_victron = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "victron")
client_victron.tls_set(cert_reqs=ssl.CERT_NONE)
client_victron.tls_insecure_set(True)
client_victron.username_pw_set(username=username_victron, password=password_victron)
# Callback Victron settings
client_victron.on_connect = on_connect_victron
client_victron.on_message = on_message_victron
client_victron.on_disconnect = on_disconnect_victron
#client_victron.on_log = on_log_victron
# Connect to VICTRON
connect_client_victron()

# Prepare mymqtt client
client_mymqtt = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1,"mymqtt") #create new instance
client_mymqtt.username_pw_set(username=username_mymqtt,password=password_mymqtt)
# Callback mymqtt settings
client_mymqtt.on_connect = on_connect_mymqtt
client_mymqtt.on_message = on_message_mymqtt
client_mymqtt.on_disconnect = on_disconnect_mymqtt
#client_mymqtt.on_log = on_log_mymqtt
# Connect to mymqtt
connect_client_mymqtt()

client_mymqtt.loop_start()
client_victron.loop_start()

while True:
    KeepAlive()
#    DataRefresh()
    log.info("........KeepAlive..............")
    sleep(5)

