#create sta list for spam. out put is sta_info.txt
import obspy
from obspy.clients.fdsn import Client
from obspy.core.utcdatetime import UTCDateTime
import os
from datetime import datetime

client=Client("EARTHSCOPE")
starttime=UTCDateTime("2025-12-01")
endtime=UTCDateTime("2025-12-31")
inventory=client.get_stations(starttime=starttime, endtime=endtime)

file=open("sta_info.txt", 'a+')
file.writelines('network staname loc lat lon elv dp start end\n')
file.close()

for network_list in inventory:
    network=network_list.code
    for station in network_list:
        sta=station.code
        stala=format(station.latitude,'.4f')
        stalo=format(station.longitude,'.4f')
        stael=station.elevation
        stadp=0
        location=00
        start=UTCDateTime(station.start_date).strftime("%Y-%m-%dT%H:%M:%S")
        try:
            end=UTCDateTime(station.end_date).strftime("%Y-%m-%dT%H:%M:%S")
        except:
            end='None'
        file=open("sta_info.txt",'a+')
        text=(f'{network} {sta} {location} {stala} {stalo} {stael} {stadp} {start} {end}\n')
        file.writelines(text)
        file.close()
