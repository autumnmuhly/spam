import os
import argparse
from obspy import UTCDateTime
from datetime import datetime, timezone
from displacement_velocity import displacement_velocity
from spam import prepare_vespa,run_calc
from grabsac import run_grabsac
import subprocess
import pathlib
import shutil
import glob

def parseArgs_master():
    parser = argparse.ArgumentParser(description='creates dir, cp files, runs spam, and prepares for looper')
    parser.add_argument('-e', '--evtlist', help="list of events", required=True)
    parser.add_argument('-c', '--channel',default='R',help='which channel? R? E? N?')
    return parser.parse_args()


def get_files(wd,evt):
    my_file = pathlib.Path('/home/amuhly/SmKS/majorarc/info_new/All.stations')
    to_file = pathlib.Path(f'{wd}/{evt}')
    shutil.copy(my_file, to_file)
    if not os.path.exists(f'/usc/data/ADEPT/Info/{evt}.event'):
        return False
    my_file = pathlib.Path(f'/usc/data/ADEPT/Info/{evt}.event')
    shutil.copy(my_file,to_file)
    return True

def formatEQList(eventfile):
    event_list=[]
    with open(eventfile, "r") as infile:
        for line in infile:
            item=line.split()
            if len(item)>1:
                print(line)
                line=line.strip()
                ID=datetime.strptime(line, "%Y-%m-%d %H:%M")
                ID=ID.strftime('%Y%m%d%H%M')
                event_list.append(ID)
            if len(item)==1:
                print('correctly formated already:)')
                event_list.append(line.strip())
    return event_list

def run_spam(event_ID):
    evt=event_ID
    wd=os.getcwd()
    if not os.path.exists(evt):
            os.mkdir(evt)
    if get_files(wd,evt):
        os.chdir(evt)
        if not os.path.exists('spam.json'):
            os.system(f'spamcalc -s All.stations -e {evt}.event --minsta 20 --grid 40000 --arrayradius 1.2 -p SKKKKS')
    else:
        with open("/home/amuhly/SmKS/majorarc/info_new/adeptBugs",'a') as file:
            file.write(f'{evt}')
    return

def pre_process_vespa(maindir,channel,evt):
    prepare_vespa()
    print(os.getcwd())
    files=glob.glob('*.sac')
    for f in files:
        os.remove(f)
    if os.path.exists('displacement_sac'):
        shutil.rmtree('displacement_sac')
    run_grabsac(channel,evt)
    displacement_velocity(evt)
    files=glob.glob('*.D.sac')
    for f in files:
        os.remove(f)
    os.chdir(maindir)
    return



args = parseArgs_master()
eventfile=args.evtlist
channel=args.channel
wd=os.getcwd()
evt_list=formatEQList(eventfile)
for evt in evt_list:
    run_spam(evt)
    pre_process_vespa(wd,channel,evt)

# args=parseArgs([])
        # args.stations='All.stations'
        # args.event=f'{evt}.event'
        # args.minsta=20
        # args.grid=40000
        # args.arrayradius=1.2
        # args.p='SKKKKS'
        #args=argparse.Namespace(stations='All.stations',earthquakes=f'{evt}.event',minsta=20,grid=40000,arrayradius=1.2,p='SKKKKS',verbose=False,region=None,)
        #run_calc(args)
        #os.system(f'spamcalc -s All.stations -e {evt}.event --minsta 20 --grid 40000 --arrayradius 1.4 -p SKS,SKKKKS --region -98 -83 33 41')