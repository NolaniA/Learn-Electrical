"""Deterministic synthetic sensor readings; no external network."""
import csv, math
with open('sensor.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['elapsed_s','temperature_c','status'])
    for i in range(120):
        w.writerow([i*5,'' if i==60 else round(25+2*math.sin(i/10),2),'offline' if i==60 else 'ok'])
print('Created sensor.csv')
