import os
import argparse
from obspy import UTCDateTime
from datetime import datetime, timezone
from displacement_velocity import displacement_velocity
from spam import prepare_vespa,run_calc
from grabsac import readStaFile,check_grabsacfile
import subprocess
import pathlib
import shutil

def parseArgs_master():
    parser = argparse.ArgumentParser(description='creates dir, cp files, runs spam, and prepares for looper')
    parser.add_argument('-e', '--evtlist', help="list of events", required=True)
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

def checkIfNeedsRunning():
    spamcheck=False
    gridpointsCheck=False
    if pathlib.Path('spam.json').exists() == True:
        spamcheck=True
    if pathlib.Path('grid_pts').exists() == True:
        gridpointsCheck=True

def run_spam(event_ID):
    evt=event_ID
    wd=os.getcwd()
    if not os.path.exists(evt):
            os.mkdir(evt)
        if good2go=get_files(wd,evt):
            if pathlib.Path('spam.json').exists() == False:
                os.system(f'spamcalc -s All.stations -e {evt}.event --minsta 20 --grid 40000 --arrayradius 1.2 -p SKKKKS')
                prepare_vespa()
                all_stations=readStaFile('station_list_total')
                for sta in all_stations:
                    check_grabsacfile(sta,evt)
                displacement_velocity(evt)
        else:
            with open("/home/amuhly/SmKS/majorarc/info_new/adeptBugs",'a') as file:
                        file.write(f'{evt}')
    except:
        print('have to make dir for evt')
        os.mkdir(evt)
        os.chdir(evt)
    print(evt)
    good2go=get_files(wd,evt)
    if good2go == True:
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
        os.system(f'spamcalc -s All.stations -e {evt}.event --minsta 20 --grid 40000 --arrayradius 1.2 -p SKKKKS')
        prepare_vespa()
        all_stations=readStaFile('station_list_total')
        with open('station_list_total','w') as inf:
            for sta in all_stations:
                if check_grabsacfile(sta,evt):
                    text=(f'{sta.netwrk} {sta.name} {sta.locCode} {sta.loc.lat} {sta.loc.lon} {0.0} {0.0} {sta.start} {sta.stop}\n')
                    inf.writelines(text)
        displacement_velocity(evt)
    else:
        print('good2go is false. event file doesnt exist in adept. wrote it out and skipping')
    os.chdir(wd)
    return



args = parseArgs_master()
eventfile=args.evtlist
evt_list=formatEQList(eventfile)
for evt in evt_list:
    run_spam(evt)

