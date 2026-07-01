import subprocess, socket, os, platform, os.path, json
from datetime import datetime
import ctypes
import winreg, psutil

def system_info_part3(): #Defense Enumeration
    defender = None
    ver_f = subprocess.run('wmic qfe get HotFixID,InstalledOn', capture_output=True, text=True)
    vers = ver_f.stdout
    line = vers.splitlines()
    if 'RUNNING' in subprocess.run('sc query WinDefend', capture_output=True, text=True).stdout:
        defender = 'RUNNING'
    else:
        defender = 'STOPPED'

    tslist_t = subprocess.run('tasklist', capture_output=True, text=True)
    output = tslist_t.stdout

    antlist = [
        "CSFalconService.exe", "CSFalconContainer.exe",
        "SentinelAgent.exe", "SentinelServiceHost.exe", "SentinelStaticEngine.exe",
        "CbDefense.exe", "RepMgr.exe", "cb.exe",
        "SenseCncProxy.exe", "SenseIR.exe", "MsSense.exe",
        "cyserver.exe", "traps.exe",
        "Ntrtscan.exe", "PccNTMon.exe", "TmListen.exe",
        "SophosFS.exe", "SavService.exe", "SophosHealth.exe",
        "Rtvscan.exe", "Smc.exe",
        "klif.exe", "klnagent.exe",
        "dwservice.exe",
        "360entclient.exe",
        "procmon.exe", "procexp.exe", "autoruns.exe",
        "tdsskiller.exe", "rkill.exe",
        "MsMpEng.exe", "msseces.exe", "NisSrv.exe", "smartscreen.exe",
        "avp.exe", "avpui.exe", "kav.exe", "kis.exe", "vrtp.exe", "kvrt.exe",
        "dwengine.exe", "dwwatch.exe", "dwebllio.exe", "spideragent.exe", "cureit.exe",
        "ekrn.exe", "egui.exe", "eset.exe",
        "AvastSvc.exe", "AvastUI.exe", "avgwdsvc.exe", "avgui.exe",
        "avguard.exe", "avgnt.exe", "avira.exe",
        "360sd.exe", "360rp.exe", "360safebox.exe", "QHActiveDefense.exe",
        "mbam.exe", "mbamservice.exe", "mbamtray.exe",
        "bdagent.exe", "vsserv.exe", "updatesrv.exe",
        "NortonSecurity.exe", "ccSvcHst.exe", "symcorpui.exe",
        "mcshield.exe", "mfevtps.exe", "mcmscsvc.exe",
        "adwcleaner.exe", "HitmanPro.exe", "Zemana.exe", "FRST.exe", "FRST64.exe"
    ]

    antlist = [name for name in antlist if name in output]

    exclus = {
        'packs': 'run as root',
        'process': 'run as root',
        'extensions': 'run as root'
    }

    if ctypes.windll.shell32.IsUserAnAdmin() == 1:
        if defender == 'RUNNING':
            try:
                reg_path = r"HKLM\SOFTWARE\Microsoft\Windows Defender\Exclusions\Paths"
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_READ)
                patches = []
                i = 0
                while True:
                    try:
                        item = winreg.EnumValue(key, i)
                        patches.append(item[0])
                        i += 1
                    except OSError:
                        break
                winreg.CloseKey(key)
                exclus['packs'] = patches
            except OSError:
                try:
                    cmd = 'reg query "HKLM\\SOFTWARE\\Microsoft\\Windows Defender\\Exclusions\\Paths"'
                    pack_do = subprocess.run(cmd, text=True, capture_output=True, shell=True, encoding='cp866')
                    if pack_do.returncode == 0 and pack_do.stdout:
                        raw_lines = pack_do.stdout.splitlines()
                        clean_paths = []
                        for l in raw_lines:
                            if "REG_DWORD" in l:
                                path = l.split("REG_DWORD")[0].strip()
                                clean_paths.append(path)
                        exclus['packs'] = clean_paths
                    else:
                        exclus['packs'] = []
                except subprocess.SubprocessError:
                    exclus['packs'] = []

            try:
                reg_path = r"HKLM\SOFTWARE\Microsoft\Windows Defender\Exclusions\Processes"
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_READ)
                patches = []
                i = 0
                while True:
                    try:
                        item = winreg.EnumValue(key, i)
                        patches.append(item[0])
                        i += 1
                    except OSError:
                        break
                winreg.CloseKey(key)
                exclus['process'] = patches
            except OSError:
                try:
                    cmd = 'reg query "HKLM\\SOFTWARE\\Microsoft\\Windows Defender\\Exclusions\\Processes"'
                    pack_do = subprocess.run(cmd, text=True, capture_output=True, shell=True, encoding='cp866')
                    if pack_do.returncode == 0 and pack_do.stdout:
                        raw_lines = pack_do.stdout.splitlines()
                        clean_paths = []
                        for l in raw_lines:
                            if "REG_DWORD" in l:
                                path = l.split("REG_DWORD")[0].strip()
                                clean_paths.append(path)
                        exclus['process'] = clean_paths
                    else:
                        exclus['process'] = []
                except subprocess.SubprocessError:
                    exclus['process'] = []

            try:
                reg_path = r"HKLM\SOFTWARE\Microsoft\Windows Defender\Exclusions\Extensions"
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_READ)
                patches = []
                i = 0
                while True:
                    try:
                        item = winreg.EnumValue(key, i)
                        patches.append(item[0])
                        i += 1
                    except OSError:
                        break
                winreg.CloseKey(key)
                exclus['extensions'] = patches
            except OSError:
                try:
                    cmd = 'reg query "HKLM\\SOFTWARE\\Microsoft\\Windows Defender\\Exclusions\\Extensions"'
                    pack_do = subprocess.run(cmd, text=True, capture_output=True, shell=True, encoding='cp866')
                    if pack_do.returncode == 0 and pack_do.stdout:
                        raw_lines = pack_do.stdout.splitlines()
                        clean_paths = []
                        for l in raw_lines:
                            if "REG_DWORD" in l:
                                path = l.split("REG_DWORD")[0].strip()
                                clean_paths.append(path)
                        exclus['extensions'] = clean_paths
                    else:
                        exclus['extensions'] = []
                except subprocess.SubprocessError:
                    exclus['extensions'] = []
        else:
            exclus['extensions'] = 'not finded'
            exclus['packs'] = 'not finded'
            exclus['process'] = 'not finded'

    dom = {
        'state': None,
        'inbound': None,
        'outbound': None,
        'log_dropped': None
    }
    pri = {
        'state': None,
        'inbound': None,
        'outbound': None,
        'log_dropped': None
    }
    pub = {
        'state': None,
        'inbound': None,
        'outbound': None,
        'log_dropped': None
    }

    firewall_output = subprocess.run(
        'chcp 437 > nul && netsh advfirewall show allprofiles',
        capture_output=True, text=True, shell=True
    )

    current_profile = None
    for line_fw in firewall_output.stdout.splitlines():
        if 'Domain Profile Settings' in line_fw:
            current_profile = 'domain'
        elif 'Private Profile Settings' in line_fw:
            current_profile = 'private'
        elif 'Public Profile Settings' in line_fw:
            current_profile = 'public'
        elif current_profile:
            if 'State' in line_fw and 'State' == line_fw.strip().split()[0]:
                value = line_fw.strip().split()[-1]
                if current_profile == 'domain':
                    dom['state'] = value
                elif current_profile == 'private':
                    pri['state'] = value
                elif current_profile == 'public':
                    pub['state'] = value
            elif 'Firewall Policy' in line_fw:
                value = line_fw.strip().split('Firewall Policy')[1].strip()
                inbound, outbound = value.split(',')
                if current_profile == 'domain':
                    dom['inbound'] = inbound.strip()
                    dom['outbound'] = outbound.strip()
                elif current_profile == 'private':
                    pri['inbound'] = inbound.strip()
                    pri['outbound'] = outbound.strip()
                elif current_profile == 'public':
                    pub['inbound'] = inbound.strip()
                    pub['outbound'] = outbound.strip()
            elif 'LogDroppedConnections' in line_fw:
                value = line_fw.strip().split()[-1]
                if current_profile == 'domain':
                    dom['log_dropped'] = value
                elif current_profile == 'private':
                    pri['log_dropped'] = value
                elif current_profile == 'public':
                    pub['log_dropped'] = value

    brandmauer = {
        'domain': dom,
        'private': pri,
        'public': pub
    }

    info_part_3 = {
        'Last_update': line,
        'WinDefender': defender,
        'antivirus': antlist,
        'exclusions': exclus,
        'AppLocker': None,
        'firewall': brandmauer
    }

    hive = winreg.HKEY_LOCAL_MACHINE
    subkey = rf"SOFTWARE\Policies\Microsoft\Windows\SrpV2"
    try:
        key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY)
        info_part_3['AppLocker'] = 'Active'
        winreg.CloseKey(key)
    except (FileNotFoundError, OSError):
        info_part_3['AppLocker'] = 'not configured'

    return info_part_3
