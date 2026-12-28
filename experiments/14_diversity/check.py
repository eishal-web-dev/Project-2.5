"""Follow-up on unseen seeds. Compare independent vs identical channels."""
from run import trial,root,ThreadPoolExecutor,csv

def pair(seed):
    rows=[]
    for fixed in [False,True]:
        r=trial(seed,repeat=fixed,personal=seed==45020)[-1 if seed==45020 else 1]
        r['same_channel']=fixed
        rows.append(r)
    assert rows[0]['adaptive']==rows[1]['adaptive']
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(root/'check.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(pair,range(45000,45021))):
            if not i:
                writer=csv.DictWriter(fp,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            fp.flush()
