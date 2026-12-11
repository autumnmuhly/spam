import os
from types import SimpleNamespace
import sys
import json
from spam import ArrayToEqlist

infilename = "spam.json"
with open(infilename, "r") as inf:
    mydata=json.load(inf)
good_arrays=[ArrayToEqlist.from_json(arr) for arr in mydata['good_arrays']]

array_sta_list=[]
with open('array_sta_list','w') as file1:
    count_array=0
    for arr in good_arrays:
        count_array+=1
        for sta in arr.array.sta_list:
                array_sta_list.append(sta)
                text=(f'{count_array} {sta.netwrk} {sta.name} {0.0} {sta.loc.lat} {sta.loc.lon} {0.0} {0.0} {sta.start} {sta.stop}\n')
                file1.writelines(text)
