#!/usr/bin/env python3
import datetime, hashlib, pathlib, re, sys, xml.etree.ElementTree as ET

logdir = pathlib.Path(sys.argv[1]); expected = int(sys.argv[2]); ev = pathlib.Path('docs/evidence'); ev.mkdir(parents=True, exist_ok=True)
xml=ET.parse('src/main/resources/logback-spring.xml').getroot()
a=xml.find("appender[@name='FILE']"); assert a is not None and a.get('class')=='ch.qos.logback.core.rolling.RollingFileAppender'
r=a.find('rollingPolicy'); assert r is not None and r.get('class')=='ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy'
assert r.findtext('fileNamePattern')=='${LOG_DIR}/app-%d{yyyy-MM-dd}.%i.log'
assert r.findtext('maxFileSize')=='10MB' and r.findtext('maxHistory')=='30'
execution=(ev/'execution-output.txt').read_text()
assert 'RUNTIME appender=RollingFileAppender policy=SizeAndTimeBasedRollingPolicy' in execution
assert 'maxHistory=30 cleanupOnStart=false root=INFO com.example=INFO statusErrors=0' in execution
assert 'WORKLOAD complete events='+str(expected) in execution
assert 'LOGBACK_STATUS Archive files will be limited to [10 MB] each.' in execution, 'Expected Logback size status missing'
active=logdir/'app.log'; assert active.is_file()
archives=sorted(logdir.glob('app-*.log'), key=lambda p: int(re.search(r'\.(\d+)\.log$',p.name).group(1)))
assert len(archives)>=2
start_date=datetime.date.fromisoformat((ev/'run-date.txt').read_text().strip())
for i,p in enumerate(archives):
 assert p.name == f'app-{start_date.isoformat()}.{i}.log',p
 assert 10*1024*1024 <= p.stat().st_size <= 10*1024*1024+2048,(p,p.stat().st_size)
files=archives+[active]; seen=set(); duplicates=0; order=[]; distribution=[]; sample=[]
pattern=re.compile(rb'ROTATION_EVENT id=(\d+) payload=')
for p in files:
 count=0; first=None; last=None; sha=hashlib.sha256()
 with p.open('rb') as f:
  for line in f:
   sha.update(line); m=pattern.search(line)
   if m:
    n=int(m.group(1)); count+=1; first=n if first is None else first; last=n
    if n in seen: duplicates+=1
    seen.add(n); order.append(n)
    if count==1: sample.append(f'{p.name} — first event (excerpt, payload shortened):\n'+line[:150].decode('utf-8','replace').rstrip()+'...\n')
 distribution.append((p,count,first,last,sha.hexdigest()))
missing=set(range(1,expected+1))-seen; unexpected=seen-set(range(1,expected+1))
assert not missing and not unexpected and duplicates==0 and order==list(range(1,expected+1))
assert distribution[-1][1] > 0 and distribution[-1][3]==expected
assert all(item[1]>0 for item in distribution)
(ev/'log-file-inventory.txt').write_text('\n'.join(f'{p.name}: {p.stat().st_size} bytes ({p.stat().st_size/1024/1024:.3f} MiB); events={c}; first={first}; last={last}' for p,c,first,last,h in distribution)+f'\nTotal: {sum(p.stat().st_size for p in files)} bytes\n')
(ev/'log-file-checksums.sha256').write_text(''.join(f'{h}  {p.name}\n' for p,c,first,last,h in distribution))
(ev/'archived-log-excerpts.txt').write_text('EXCERPTS only; synthetic payload shortened. Full logs remain local.\n\n'+''.join(sample))
summary=(f'Application execution: PASS\nRollingFileAppender configuration: PASS\nSizeAndTimeBasedRollingPolicy runtime: PASS\nMaximum file size: 10MB = 10485760 bytes\nArchive retention: 30 daily periods; cleanup on start: false\nActive app.log: PASS\nMultiple indexed daily archives: PASS ({len(archives)})\nArchive sizes near 10 MiB: PASS\nEvent continuity: PASS (expected={expected}, recovered={len(order)}, unique={len(seen)}, missing={len(missing)}, duplicates={duplicates}, unexpected={len(unexpected)})\nActive file receives final event: PASS\nRuntime 30-day retention deletion: NOT EMPIRICALLY VERIFIED\nOverall verification: PASS\n')
(ev/'verification-summary.txt').write_text(summary)
print(summary,end='')
