"""Run with python tests/check_v3.py /path/to/esphome/dsmr_parser (1.12.0)."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import yaml

root = Path(__file__).resolve().parents[1]
v3 = root / 'p1meterkit-v3'
lib = Path(sys.argv[1]).resolve()
assert json.loads((lib/'library.json').read_text())['version'] == '1.12.0'
source = (v3/'base.yaml').read_text()
assert 'crc_check: false' in source and 'gas_mbus_id: "1"' in source
script = (v3/'selftest.yaml').read_text()
cfg = yaml.safe_load(script)
assert cfg['script'][0]['mode']=='single' and 'on_boot' not in script
assert cfg['shs_selftest']['on_request']['then']==[{'script.execute':'shs_run_selftest'}]
assert cfg['logger']['initial_level']=='NONE' and cfg['logger']['logs']=={'shs_test':'INFO'}
for suffix in ('','-cloud'):
    entry = 'p1meterkit'+suffix
    profile = 'p1meterkit-v3'+suffix
    assert 'shs_test_profile: "'+profile+'"' in (v3/(entry+'.yaml')).read_text()
    assert (v3/(entry+'-factory-hardware-test.yaml')).read_text().split('packages:')[1].strip()=='product: !include '+entry+'.yaml'
    logs = re.findall(r'ESP_LOGI\("shs_test", ("SHS_TEST/1 (?:\\.|[^"\\])*")',script.replace('${shs_test_profile}',profile))
    events = []
    for msg in logs:
        text = json.loads(msg)
        line = text % ((42.0,) if '%.1f' in text else ('pass',) if '%s' in text else ())
        assert len(line.encode())+128<=cfg['logger'].get('tx_buffer_size',512)
        events.append(json.loads(line.split(' ',1)[1]))
    assert len(events)==10 and events[0]['profile']==profile and events[0]['timeout']==15
    assert [t['id'] for t in events[0]['tests']]==['firmware','temperature','humidity','p1_input']
    assert [t['status'] for t in events if t.get('id')=='p1_input']==['pass','fail','skip']
    assert events[-1]['type']=='result'
    print(profile, 'begin',len(json.loads(logs[0])), 'bytes, alias and JSON OK',flush=True)

# Extract the exact two gas lambdas. Stand in only for ESPHome's preferences.
gases = yaml.safe_load(source.replace('!lambda',''))['sensor']
fields = next(s for s in gases if s['platform']=='dsmr')
host = '''
struct Flag {
  bool current = false, staged = false;
  void update() { staged = current; }
} nl, be;
auto *gas_seen_positive_nl = &nl, *gas_seen_positive_be = &be;
bool saved_nl = false, saved_be = false;
unsigned syncs=0;
struct Prefs {void sync(){saved_nl=nl.staged; saved_be=be.staged; ++syncs;}} prefs;
auto *global_preferences=&prefs;
void reboot(){nl.current=saved_nl; be.current=saved_be;}
#define id(flag) ((flag)->current)
'''
for region,key in [('nl','gas_delivered'),('be','gas_delivered_be')]:
    host+='std::optional<float> filter_'+region+'(float x){\n'+fields[key]['filters'][0]['lambda']+'\n}\n'
with tempfile.TemporaryDirectory(dir=root/'tests') as td:
    dest=Path(td)
    (dest/'filters.inc').write_text(host)
    for name in ['v3_usb','v3_dsmr']:
        subprocess.run([os.environ.get('CXX','clang++'),'-std=c++20','-Wall','-Wextra','-Werror','-fno-modules',
                        '-I',str(v3/'components/shs_selftest'),'-I',td,'-isystem',str(lib/'src'),
                        str(root/'tests'/(name+'.cpp')),'-o',str(dest/name)],check=True,env={**os.environ,'TMPDIR':td})
        subprocess.run([str(dest/name)],check=True,cwd=td)
        print(name,'passed',flush=True)
