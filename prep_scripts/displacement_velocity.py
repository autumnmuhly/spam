from obspy.core import read 
import os 
import shutil

def displacement_velocity(evt):
    dirc = evt
    print(dirc)
    # if not os.path.exists('displacement_sac'):
    #     os.mkdir('displacement_sac')
    sac_files='*.sac'
    st=read(sac_files)
    for tr in st:
        station=tr.stats.station
        network=tr.stats.network
        channel=tr.stats.channel
        locCode=tr.stats.location
        new_trace=tr.differentiate(method='gradient')
        if not locCode:
            locCode ='00' 
        new_trace.write(f'{dirc}.{station}.{network}.{locCode}.{channel}.V.sac', format="sac")
        #shutil.move(f'{dirc}.{network}.{station}.{locCode}.{channel}.D.sac','displacement_sac')
    return
