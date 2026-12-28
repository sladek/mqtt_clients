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
# broker_address_mymqtt = "nassynology.ddns.net"
broker_address_mymqtt = "192.168.1.10" 
username_mymqtt = "pi"
password_mymqtt = "slademla"

# Topics - mymqtt all topics
#------------------------------------------------
topic_test_switch =  "/myhome/led/switch"
#------------------------------------------------
# SmartShunt 500A/50mV
topic_shunt_voltage = "/myhome/shunt/voltage"
topic_shunt_current = "/myhome/shunt/current"
topic_shunt_power = "/myhome/shunt/power"
#------------------------------------------------
# Topics Multi RS PV_panels
topic_pv_string_1_voltage = "/myhome/pv_string_1/voltage"
topic_pv_string_2_voltage = "/myhome/pv_string_2/voltage"
topic_pv_string_1_power = "/myhome/pv_string_1/power"
topic_pv_string_2_power = "/myhome/pv_string_2/power"
topic_pv_string_1_current = "/myhome/pv_string_1/current"
topic_pv_string_2_current = "/myhome/pv_string_2/current"
topic_pv_yield_power = "/myhome/pv_yield/power"
# Topic MULTI RS statuses
topic_inverter_state = "/myhome/battery/state"
topic_multi_state =  "/myhome/multi/state"
topic_multi_relay_state =  "/myhome/multi/relay/state"
#topic_multi_relay_status =  "/myhome/multi/relay/status"
#---------------------------------------------------------
topic_inverter_ac_voltage = "/myhome/inverter/ac/voltage"
topic_inverter_ac_current = "/myhome/inverter/ac/current"
topic_inverter_ac_power = "/myhome/inverter/ac/power"
#---------------------------------------------------------------------
# Topics JK BMS 
topic_jk_bms_soc = "/myhome/battery_jk_bms/soc"
topic_jk_bms_voltage = "/myhome/battery_jk_bms/voltage"
topic_jk_bms_current = "/myhome/battery_jk_bms/current"
topic_jk_bms_power = "/myhome/battery_jk_bms/power"
topic_jk_bms_cell_max = "/myhome/battery_jk_bms/cell_max"
topic_jk_bms_cell_min = "/myhome/battery_jk_bms/cell_min"
topic_jk_bms_cell_diff = "/myhome/battery_jk_bms/cell_difference"
topic_jk_bms_cell_1 = "/myhome/battery_jk_bms/cell_1"
topic_jk_bms_cell_2 = "/myhome/battery_jk_bms/cell_2"
topic_jk_bms_cell_3 = "/myhome/battery_jk_bms/cell_3"
topic_jk_bms_cell_4 = "/myhome/battery_jk_bms/cell_4"
topic_jk_bms_cell_5 = "/myhome/battery_jk_bms/cell_5"
topic_jk_bms_cell_6 = "/myhome/battery_jk_bms/cell_6"
topic_jk_bms_cell_7 = "/myhome/battery_jk_bms/cell_7"
topic_jk_bms_cell_8 = "/myhome/battery_jk_bms/cell_8"
topic_jk_bms_cell_9 = "/myhome/battery_jk_bms/cell_9"
topic_jk_bms_cell_10 = "/myhome/battery_jk_bms/cell_10"
topic_jk_bms_cell_11 = "/myhome/battery_jk_bms/cell_11"
topic_jk_bms_cell_12 = "/myhome/battery_jk_bms/cell_12"
topic_jk_bms_cell_13 = "/myhome/battery_jk_bms/cell_13"
topic_jk_bms_cell_14 = "/myhome/battery_jk_bms/cell_14"
topic_jk_bms_cell_15 = "/myhome/battery_jk_bms/cell_15"
topic_jk_bms_cell_16 = "/myhome/battery_jk_bms/cell_16"
topic_jk_bms_cell_max_id = "/myhome/battery_jk_bms/cell_max_id"
topic_jk_bms_cell_min_id = "/myhome/battery_jk_bms/cell_min_id"
#-----------------------------------------

# VICTRON battery topics for keepalive
BAT_Voltage = "battery/+/Dc/0/Voltage"
BAT_Current = "battery/+/Dc/0/Current"
BAT_Power = "battery/+/Dc/0/Power"
#VICTRON charger topics for keepalive
Charger_Voltage = "solarcharger/+/Dc/0/Voltage"
Charger_Current = "solarcharger/+/Dc/0/Current"
# VICTRON photovoltaic topics for keepalive
PV_Voltage = "multi/0/Pv/+/V/"
PV_Yield_Power = "solarcharger/+/Yield/Power"
# VICTRON inverter topics for keepalive
Inverter_Ac_Voltage = "inverter/277/Ac/Out/L1/V"
Inverter_Ac_Current = "inverter/277/Ac/Out/L1/A"
# VICTRON inverter topics for keepalive
InverterCharger_Dc_Current = "system/0/Dc/InverterCharger/Current"
InverterCharger_Dc_Power = "system/0/Dc/InverterCharger/Power"

# Prepare topic list for selective keepalive.
topics = []
topics.append(BAT_Voltage)
topics.append(BAT_Current)
topics.append(BAT_Power)
topics.append(Charger_Voltage)
topics.append(Charger_Current)
topics.append(PV_Voltage)
topics.append(PV_Yield_Power)
topics.append(Inverter_Ac_Voltage)
topics.append(InverterCharger_Dc_Current)
topics.append(InverterCharger_Dc_Power)
payload = json.dumps(topics)

# Victron SmartShunt 500A/50mV topics
topic_victron_shunt_voltage = "N/c0619ab29498/battery/277/Dc/0/Voltage"
topic_victron_shunt_current = "N/c0619ab29498/battery/277/Dc/0/Current"
topic_victron_shunt_power = "N/c0619ab29498/battery/277/Dc/0/Power"
# Victron inverter topics
topic_victron_inverter_dc_voltage = "N/c0619ab29498/battery/279/Dc/0/Voltage"
topic_victron_inverter_dc_current = "N/c0619ab29498/battery/279/Dc/0/Current"
topic_victron_inverter_dc_power = "N/c0619ab29498/battery/279/Dc/0/Power"
# Victron Multi status
topic_victron_inverter_state = "N/c0619ab29498/multi/0/State"
topic_victron_multi_state = "N/c0619ab29498/multi/0/Mode"
topic_victron_relay_state = "N/c0619ab29498/multi/0/Relay/0/State"
topic_victron_relay_state_write = "W/c0619ab29498/multi/0/Relay/0/State"
# Victron solarcharger topics
topic_victron_solarcharger_voltage = "N/c0619ab29498/solarcharger/279/Dc/0/Voltage"
topic_victron_solarcharger_current = "N/c0619ab29498/solarcharger/279/Dc/0/Current"
topic_victron_solarcharger_pv_voltage = "N/c0619ab29498/multi/0/Pv/0/V"
topic_victron_solarcharger_state = "N/c0619ab29498/multi/0/State"
# Victron Multi RS PV topics
topic_victron_solarcharger_pv_1_voltage = "N/c0619ab29498/multi/0/Pv/0/V"
topic_victron_solarcharger_pv_2_voltage = "N/c0619ab29498/multi/0/Pv/1/V"
topic_victron_solarcharger_pv_1_power = "N/c0619ab29498/multi/0/Pv/0/P"
topic_victron_solarcharger_pv_2_power = "N/c0619ab29498/multi/0/Pv/1/P"
topic_victron_solarcharger_pv_yield_power = "N/c0619ab29498/multi/0/Yield/Power"
# Victron Multi RS Inverter topics
topic_victron_inverter_ac_voltage = "N/c0619ab29498/multi/0/Ac/Out/L1/V"
topic_victron_inverter_ac_current = "N/c0619ab29498/multi/0/Ac/Out/L1/I"
topic_victron_inverter_ac_power = "N/c0619ab29498/multi/0/Ac/Out/L1/P"
# InverterCharger topics
topic_victron_invertercharger_dc_power = "N/c0619ab29498/system/0/Dc/Battery/Power"
topic_victron_invertercharger_dc_current = "N/c0619ab29498/system/0/Dc/Battery/Current"
# JK-BMS topics
topic_victron_jk_bms_soc = "N/c0619ab29498/battery/1/Soc"
topic_victron_jk_bms_voltage = "N/c0619ab29498/battery/1/Dc/0/Voltage"
topic_victron_jk_bms_current = "N/c0619ab29498/battery/1/Dc/0/Current"
topic_victron_jk_bms_power = "N/c0619ab29498/battery/1/Dc/0/Power"
topic_victron_jk_bms_cell_max = "N/c0619ab29498/battery/1/System/MaxCellVoltage"
topic_victron_jk_bms_cell_min = "N/c0619ab29498/battery/1/System/MinCellVoltage"
topic_victron_jk_bms_cell_diff = "N/c0619ab29498/battery/1/Voltages/Diff"
topic_victron_jk_bms_cell_1 = "N/c0619ab29498/battery/1/Voltages/Cell1"
topic_victron_jk_bms_cell_2 = "N/c0619ab29498/battery/1/Voltages/Cell2"
topic_victron_jk_bms_cell_3 = "N/c0619ab29498/battery/1/Voltages/Cell3"
topic_victron_jk_bms_cell_4 = "N/c0619ab29498/battery/1/Voltages/Cell4"
topic_victron_jk_bms_cell_5 = "N/c0619ab29498/battery/1/Voltages/Cell5"
topic_victron_jk_bms_cell_6 = "N/c0619ab29498/battery/1/Voltages/Cell6"
topic_victron_jk_bms_cell_7 = "N/c0619ab29498/battery/1/Voltages/Cell7"
topic_victron_jk_bms_cell_8 = "N/c0619ab29498/battery/1/Voltages/Cell8"
topic_victron_jk_bms_cell_9 = "N/c0619ab29498/battery/1/Voltages/Cell9"
topic_victron_jk_bms_cell_10 = "N/c0619ab29498/battery/1/Voltages/Cell10"
topic_victron_jk_bms_cell_11 = "N/c0619ab29498/battery/1/Voltages/Cell11"
topic_victron_jk_bms_cell_12 = "N/c0619ab29498/battery/1/Voltages/Cell12"
topic_victron_jk_bms_cell_13 = "N/c0619ab29498/battery/1/Voltages/Cell13"
topic_victron_jk_bms_cell_14 = "N/c0619ab29498/battery/1/Voltages/Cell14"
topic_victron_jk_bms_cell_15 = "N/c0619ab29498/battery/1/Voltages/Cell15"
topic_victron_jk_bms_cell_16 = "N/c0619ab29498/battery/1/Voltages/Cell16"
topic_victron_jk_bms_cell_max_id = "N/c0619ab29498/battery/1/System/MaxVoltageCellId"
topic_victron_jk_bms_cell_min_id = "N/c0619ab29498/battery/1/System/MinVoltageCellId"

# Prepare topic list for subscription to VICTRON mqtt topics
QOS = 0
MQTT_TOPIC = [
(topic_victron_shunt_voltage, QOS), 
(topic_victron_shunt_current, QOS), 
(topic_victron_shunt_power, QOS), 
(topic_victron_inverter_dc_current, QOS), 
(topic_victron_inverter_dc_power, QOS),
(topic_victron_inverter_state, QOS),
(topic_victron_multi_state, QOS), 
(topic_victron_relay_state, QOS),
(topic_victron_solarcharger_voltage, QOS), 
(topic_victron_solarcharger_state, QOS),
(topic_victron_solarcharger_current, QOS), 
(topic_victron_solarcharger_pv_voltage, QOS),
(topic_victron_solarcharger_pv_1_voltage, QOS),
(topic_victron_solarcharger_pv_2_voltage, QOS),
(topic_victron_solarcharger_pv_1_power, QOS),
(topic_victron_solarcharger_pv_2_power, QOS),
(topic_victron_solarcharger_pv_yield_power, QOS),
(topic_victron_inverter_ac_voltage, QOS),
(topic_victron_inverter_ac_current, QOS),
(topic_victron_inverter_ac_power, QOS),
(topic_victron_invertercharger_dc_current, QOS),
(topic_victron_invertercharger_dc_power, QOS),
(topic_victron_jk_bms_soc, QOS),
(topic_victron_jk_bms_voltage, QOS),
(topic_victron_jk_bms_current, QOS),
(topic_victron_jk_bms_power, QOS),
(topic_victron_jk_bms_cell_max, QOS),
(topic_victron_jk_bms_cell_min, QOS),
(topic_victron_jk_bms_cell_diff, QOS),
(topic_victron_jk_bms_cell_1, QOS),
(topic_victron_jk_bms_cell_2, QOS),
(topic_victron_jk_bms_cell_3, QOS),
(topic_victron_jk_bms_cell_4, QOS),
(topic_victron_jk_bms_cell_5, QOS),
(topic_victron_jk_bms_cell_6, QOS),
(topic_victron_jk_bms_cell_7, QOS),
(topic_victron_jk_bms_cell_8, QOS),
(topic_victron_jk_bms_cell_9, QOS),
(topic_victron_jk_bms_cell_10, QOS),
(topic_victron_jk_bms_cell_11, QOS),
(topic_victron_jk_bms_cell_12, QOS),
(topic_victron_jk_bms_cell_13, QOS),
(topic_victron_jk_bms_cell_14, QOS),
(topic_victron_jk_bms_cell_15, QOS),
(topic_victron_jk_bms_cell_16, QOS),
(topic_victron_jk_bms_cell_max_id, QOS),
(topic_victron_jk_bms_cell_min_id, QOS),
]
MYMQTT_TOPIC = [
(topic_multi_relay_state, QOS),
]
# Global variables
pvv = 0.0
battery_voltage = 0.0
battery_current = 0.0
battery_power = 0.0
inverter_current = 0.0
inverter_power = 0.0
battery_charge_current = 0.0
battery_charge_power = 0.0
pv1_power = 0.0
pv1_voltage = 0.0
pv1_current = 0.0
pv2_power = 0.0
pv2_voltage = 0.0
pv2_current = 0.0
jk_bms_current = 0.0
state = 0.0


def calculate_battery_charge():
    battery_charge_current = battery_current + inverter_current
    battery_charge_power = battery_power + inverter_power
    log.debug("Battery charge: %s, Battery power: %s", battery_charge_current, battery_charge_power )

# Define keepalive with topics
def KeepAlive():
    client_victron.publish("R/c0619ab29498/keepalive",payload)
    log.debug("Victron KeepAlive sent with payload\n%s", payload)

def connect_client_victron():
    while True:
        log.debug("Trying to connect to VICTRON")
        result = client_victron.connect(broker_address_victron, port=8883)
        if result == 0:
            log.debug("Succesfully connected to VICTRON.")
            return
        sleep(1)

#Victron connections 
def on_connect_victron(client, userdata, flags, rc, properties):
    if rc==0:
        log.info("Connected to victron MQTT. I will try to subscribe now.")
        errorcode = client.subscribe(MQTT_TOPIC)
        log.info("Victron MQTT subscription result: %s", errorcode)
        log.info("Subscribed to Victron MQTT server.")
    else:
        log.warning("Connection to victron not ok!\nrc=%s", rc)

def on_disconnect_victron(client, userdata, flags, rc, properties):
    log.warning("Disconnected from VICTRON. \nrc=%s", rc)
#    connect_client_victron()
    # auto-reconnect is already in progress via loop-start

#mymqtt connections
def connect_client_mymqtt():
    while True:
        log.debug("Trying to connect to my mqtt")
        result = client_mymqtt.connect(broker_address_mymqtt)
        if result == 0:
            log.debug("Succesfully connected to mymqqt.")
            return
        sleep(1)

def on_connect_mymqtt (client, userdata, flags, rc, properties):
    if rc==0:
        log.info("Connected to client_mymqtt. I will try to subscribe now.")
        errorcode = client.subscribe(MYMQTT_TOPIC)
        log.info("My MQTT subscription result: %s", errorcode)
        log.info("Subscribed to my MQTT.")
    else:
        log.warning("Connected to mymqtt not ok!\nrc=%s", rc)

def on_disconnect_mymqtt(client, userdata, flags, rc, properties):
    log.warning("disconnected from mymqtt. \nrc=%s\n I will try to connect again.", rc)
#    connect_client_mymqtt()
    # auto-reconnect is already in progress via loop-start

# On mesage from mymqtt
def on_message_mymqtt(client, userdata, message):
    log.debug("Mymqtt topic: %s", message.topic)
    value = json.loads(message.payload.decode("utf-8")) #How to get a value from json"
    log.debug("Value: %s", message.payload)
#    if val["value"] == None :
#        log.warning("Incomming message from topic %s contains no value %s. Skipping its processing", message.topic, val)
#        return
    if message.topic == topic_multi_relay_state :
#        value = val["value"]
        payload = json.dumps({"value": value})
        client_victron.publish(topic_victron_relay_state_write, payload)
        log.debug("On message Relay state  = %s", payload )

# On mesage from VICTRON
def on_message_victron(client, userdata, message):
    global pvv,battery_voltage, battery_current, battery_power, inverter_current
    global pv1_voltage, pv1_power, pv2_voltage, pv2_power, jk_bms_current,state
    log.debug("Topic: %s", message.topic)
    val = json.loads(message.payload.decode("utf-8")) #How to get a value from json"
    if val["value"] == None :
        log.warning("Incomming message from topic %s contains no value %s. Skipping its processing", message.topic, val)
        return
# SmartShunt 500A/50mV  topics
    if message.topic == topic_victron_shunt_voltage :
        value = val["value"]
        client_mymqtt.publish(topic_shunt_voltage, value)
        log.debug("Shunt voltage = %sV", '{:.1f}'.format(value))
#        calculate_battery_charge()
    elif message.topic == topic_victron_shunt_current :
        value = val["value"]
        client_mymqtt.publish(topic_shunt_current, value)
        log.debug("Shunt current = %s ",'{:.1f}'.format(value))
        calculate_battery_charge()
    elif message.topic == topic_victron_shunt_power :
        value = val["value"]
        client_mymqtt.publish(topic_shunt_power , value)
        log.debug("Shunt power = %sW", '{:.1f}'.format(value))
#        calculate_battery_charge()
# Multi RS relay  topics
    elif message.topic == topic_victron_relay_state :
        value = val["value"]
        client_mymqtt.publish(topic_multi_relay_state, value)
        log.debug("Relay state = %s", '{:.0f}'.format(value))
#inverter  topic.
    elif message.topic == topic_victron_inverter_dc_current :
        inverter_current = val["value"]
        client_mymqtt.publish(topic_inverter_dc_current , inverter_current)
        log.debug("Inverter current = %sW", '{:.3f}'.format(inverter_current))
    elif message.topic == topic_victron_inverter_dc_power :
        inverter_power = val["value"]
        client_mymqtt.publish(topic_inverter_dc_power , inverter_power)
        log.debug("Inverter power = %sW", '{:.3f}'.format(inverter_power))
    elif message.topic == topic_victron_inverter_state :
        state = val["value"]
        if jk_bms_current < -0.0 :
            state = " Discharge "
        else :
            if state == 3 :
                state = " Bulk       "
            elif state == 4 :
                state = " Absorbtion "
            elif state == 5 :
                state = " Float      "
            elif state == 6 :
                state = " Storage    "
            elif state == 0:
                state = " OFF        "
            elif state == 9:
                state = " Inverting  " 
        client_mymqtt.publish(topic_inverter_state , state)
        log.debug("Inverter state =%s", state)
    elif message.topic == topic_victron_multi_state :
        value = val["value"]
        if value == 1 :
            value = "Charger ON / Inverter OFF "
        elif value == 2 :
            value = "Charger OFF / Inverter ON."
        elif value == 3 :
            value = "Charger ON /Inverter ON"
        elif value == 4 :
            value = "Charger OFF / Inverter OFF"
        client_mymqtt.publish(topic_multi_state , value)
        log.debug("Inverter power = %s", value)
# Inverter AC topics
    elif message.topic == topic_victron_inverter_ac_current :
        value = val["value"]
        client_mymqtt.publish(topic_inverter_ac_current, value)
        log.debug("Inverter AC current = %sA",'{:.1f}'.format(value))
    elif message.topic == topic_victron_inverter_ac_power :
        value = val["value"]
        client_mymqtt.publish(topic_inverter_ac_power, value)
        log.debug("Inverter AC power = %sW",'{:.1f}'.format(value))
    elif message.topic == topic_victron_inverter_ac_voltage :
        value = val["value"]
        client_mymqtt.publish(topic_inverter_ac_voltage, value)
        log.debug("Inverter AC voltage = %sV",'{:.0f}'.format(value))
# Multi RS PV panels topics
    elif message.topic == topic_victron_solarcharger_pv_1_voltage :
        value = val["value"]
        pv1_voltage = value
        if pv1_power == 0.0:
           log.warning("Because pv1_power is 0.0 I will set pv1_current directly to 0.0.")
           pv1_current = 0.0
        elif pv1_voltage == 0.0:
           log.warning("Because pv1_voltage is 0.0 I will set pv1_current directly to 0.0 to prevent division by zero")
           pv1_current = 0.0
        else :
           pv1_current = pv1_power/pv1_voltage
        if value < 10 :
           value = 0.0
        client_mymqtt.publish(topic_pv_string_1_voltage, value)
        client_mymqtt.publish(topic_pv_string_1_current, pv1_current)
        log.debug("PV panels 1 voltage = %sV",'{:.1f}'.format(value))
    elif message.topic == topic_victron_solarcharger_pv_2_voltage :
        value = val["value"]
        pv2_voltage = value
        if pv2_power == 0.0 :
           log.warning("Because pv2_power is 0.0 I will set pv2_current directly to 0.0.")
           pv2_current = 0.0
        elif pv2_voltage == 0.0:
           log.warning("Because pv2_voltage is 0.0 I will set pv2_current directly to 0.0 to prevent division by zero")
           pv2_current = 0.0
        else :
           pv2_current = pv2_power/pv2_voltage
        if value < 10 :
           value = 0
        client_mymqtt.publish(topic_pv_string_2_voltage, value)
        client_mymqtt.publish(topic_pv_string_2_current, pv2_current)
        log.debug("PV panels 2 voltage = %sV",'{:.3f}'.format(value))
        log.debug("PV panels 2 voltage = %sV",'{:.3f}'.format(pv2_current))
    elif message.topic == topic_victron_solarcharger_pv_1_power :
        value = val["value"]
        pv1_power = value
        client_mymqtt.publish(topic_pv_string_1_power, value)
        log.debug("PV string 1 power = %sW",'{:.3f}'.format(value))
    elif message.topic == topic_victron_solarcharger_pv_2_power :
        value = val["value"]
        pv2_power = value
        client_mymqtt.publish(topic_pv_string_2_power, value)
        log.debug("PV string 2 power = %sW",'{:.3f}'.format(value))
    elif message.topic == topic_victron_solarcharger_pv_yield_power :
        value = val["value"]
        client_mymqtt.publish(topic_pv_yield_power, value)
        log.debug("PV panels yield power = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_solarcharger_current :
        Pv_current = val["value"]
        client_mymqtt.publish(topic_pv_string_current, Pv_current)
        log.debug("PV panels curent = %sA",'{:.3f}'.format(Pv_current))
    elif message.topic == topic_victron_solarcharger_pv_yield_power :
        Pv_power = val["value"]
        client_mymqtt.publish(topic_pv_string_power, Pv_power)
        log.debug("PV panels power = %sW",'{:.3f}'.format(Pv_power))
        if pvv != 0.0 :
            Pv_current = Pv_power / pvv
            client_mymqtt.publish(topic_pv_string_current, Pv_current)
            log.debug("PV panels current = %sA",'{:.3f}'.format(Pv_current))
# JK BMS topics
    elif message.topic == topic_victron_jk_bms_soc :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_soc, value)
        log.debug("JK BMS SOC = %s%",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_voltage :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_voltage, value)
        log.debug("JK BMS Voltage = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_current :
        value = val["value"]
        jk_bms_current = value
#        if value < -0.0 :
#           state = "Discharge"
#        else :
#            state = state
#            if state == 3 :
#                state = " Bulk       "
#            elif state == 4 :
#                state = " Absorbtion "
#            elif state == 5 :
#                state = " Float      "
#            elif state == 6 :
#                state = " Storage    "
#            elif state == 0:
#                state = " Discharge  "
#            elif state == 9:
#                state = " Discharge  "
        client_mymqtt.publish(topic_inverter_state , state)
        client_mymqtt.publish(topic_jk_bms_current, value)
        log.debug("JK BMS Current = %sA",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_power :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_power, value)
        log.debug("JK BMS Power = %sW",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_max :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_max, value)
        log.debug("JK BMS CellMax = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_min :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_min, value)
        log.debug("JK BMS CellMin = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_diff :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_diff, value)
        log.debug("JK BMS CellDiff = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_1 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_1, value)
        log.debug("JK BMS Cell 1 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_2 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_2, value)
        log.debug("JK BMS Cell 2 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_3 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_3, value)
        log.debug("JK BMS Cell 3 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_4 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_4, value)
        log.debug("JK BMS Cell 4 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_5 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_5, value)
        log.debug("JK BMS Cell 5 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_6 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_6, value)
        log.debug("JK BMS Cell 6 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_7 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_7, value)
        log.debug("JK BMS Cell 7 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_8 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_8, value)
        log.debug("JK BMS Cell 8 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_9 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_9, value)
        log.debug("JK BMS Cell 9 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_10 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_10, value)
        log.debug("JK BMS Cell 10 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_11 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_11, value)
        log.debug("JK BMS Cell 11 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_12 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_12, value)
        log.debug("JK BMS Cell 12 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_13 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_13, value)
        log.debug("JK BMS Cell 13 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_14 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_14, value)
        log.debug("JK BMS Cell 14 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_15 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_15, value)
        log.debug("JK BMS Cell 15 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_16 :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_16, value)
        log.debug("JK BMS Cell 16 = %sV",'{:.3f}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_max_id :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_max_id, value)
        log.debug("JK BMS Cell Max Id = %s",'{:.0}'.format(value))
    elif message.topic == topic_victron_jk_bms_cell_min_id :
        value = val["value"]
        client_mymqtt.publish(topic_jk_bms_cell_min_id, value)
        log.debug("JK BMS Cell Min Id = %s",'{:.0}'.format(value))
        log.debug("........END..............")

def on_log_victron(client, userdata, level, buff):
    log.debug("Victron: Level is %s",level)
    log.debug(buff)

def on_log_mymqtt(client, userdata, level, buff):
    log.debug("MyMqtt: Level is %s",level)
    log.debug(buff)

# Configure logging
log_file_name = "/var/log/VICTRON/main.log"
log = logging.getLogger("Rotating Log")
log.setLevel(logging.INFO)
# create logging formatter
logFormatter = logging.Formatter(fmt='%(asctime)s - %(levelname)s - %(message)s')

# add a rotating handler
handler = RotatingFileHandler(log_file_name, maxBytes=10240000, backupCount=10)
handler.setFormatter(logFormatter)
log.addHandler(handler)

# Prepare Victro client
client_victron = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="victron")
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
client_mymqtt = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id="mymqtt") #create new instance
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
    log.debug("........KeepAlive..............")
    sleep(5)
 