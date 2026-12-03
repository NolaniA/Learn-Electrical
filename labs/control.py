"""First-order plant, illustrative PI controller. No physical I/O."""
import csv
kp,ki,dt=2.0,0.5,0.1
y=integral=0.0
with open('control.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['time','setpoint','output','control'])
    for i in range(301):
        e=1-y; candidate=integral+e*dt; raw=kp*e+ki*candidate; u=max(0,min(2,raw))
        if raw==u or (raw>2 and e<0) or (raw<0 and e>0): integral=candidate
        w.writerow([round(i*dt,2),1,round(y,5),round(u,5)]);y+=dt*(u-y)/2
print('Created control.csv')
