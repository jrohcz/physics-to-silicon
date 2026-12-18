"""Only cached files. Never contacts the Lenovo during a timed experiment."""
from bench import *
def next_end(cfg):
    stamp=datetime.datetime.fromisoformat(cfg['utc'])
    return stamp+datetime.timedelta(seconds=cfg.get('seconds',0)+.1)
def view():
    for lab,folder,count in [('28A','contact',16),('28B','inquiry',16),('28C','seasons',8),('28E','old-water',16),('28F','language',8)]:
        path=RESULTS/folder
        completed=sorted(path.glob('[0-9][0-9]/assessment.json'))
        pending=[p for p in path.glob('*/request.json') if not p.with_name('assessment.json').is_file()]
        if not (completed or pending or path.exists()):continue
        print(lab,'%d/%d'%(len(completed),count),end=' ')
        if (path/'series.json').exists():print('closed',get(path/'series.json')['result'])
        else:
            print()
            for p in pending:
                cfg=get(p)
                print(' ',p.parent.name,cfg['utc'],'expected',next_end(cfg).isoformat(),
                      'receipt' if p.with_name('receipt.json').exists() else 'no receipt')
        if completed and '--last' in sys.argv:print(get(completed[-1]))
    for loc in ('after/hardware','late/trials','again/assessment','old-water/seal','old-water/finish','lab-controls/3/assessment'):
        p=RESULTS/(loc+'.json')
        if p.exists():print(loc,'present')
if __name__=='__main__':view()
