#grab sacfiles from a local or remote directory
import os
import obspy
import argparse
from spam import Station,Location
import glob
import shutil
import numpy as np

def parseArgs():
    parser = argparse.ArgumentParser(description='creates dir, cp files, runs spam, and prepares for looper')
    parser.add_argument('-c', '--channel', help="component, R T or Z default is R", default='R' )
    parser.add_argument('-e', '--eventname', help="eventname", required=True )
    return parser.parse_args()


def readStaFile(stafile):
    sta_list = []
    with open('station_list_total', "r") as infile:
        for line in infile:
            items = line.split()
            loc=Location(items[3],items[4])
            start=f'{items[7]}{items[8]}'
            stop=f'{items[9]}{items[10]}'
            sta_list.append(Station(items[1],items[0],loc,start,stop,items[2]))
    return sta_list

def check_grabsacfile(station,evt_name,channel):
    """
    Removes sac files with bad amplitude value.
    takes in a single sac file. retruns a list of sacfiles that are not broken.
    """
    wd=os.getcwd()
    name=f'/usc/data/ADEPT/{evt_name}/{evt_name}.{station.name}.{station.netwrk}.{station.locCode}.BH{channel}.D.sac'
    print(name)
    if not os.path.exists(name):
        return False
    shutil.copy2(name,wd)
    stream=obspy.read(f'{evt_name}.{station.name}.{station.netwrk}.{station.locCode}.BH{channel}.D.sac',debug_headers=True)
    start=stream[0].stats.starttime
    newtrace=stream[0].trim(start+1600,start+3000)
    traceArray=newtrace.data
    if (newtrace.stats.npts ==0 or np.any(np.isnan(traceArray)) or np.sum(traceArray==0.0) >1):
        for sac in glob.glob(f'{evt_name}.{station.name}.{station.netwrk}.{station.locCode}.BH{channel}.D.sac'):
            os.remove(sac)
        return False
    return True


args = parseArgs()
channel=args.channel
eq_name = args.eventname
all_stations=readStaFile('station_list_total')
with open('station_list_total','w') as inf:
    for sta in all_stations:
        if check_grabsacfile(sta,eq_name,channel):
            text=(f'{sta.netwrk} {sta.name} {sta.locCode} {sta.loc.lat} {sta.loc.lon} {0.0} {0.0} {sta.start} {sta.stop}\n')
            inf.writelines(text)



