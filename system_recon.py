import subprocess, socket, os, platform, os.path, json
from datetime import datetime
import ctypes
import winreg, psutil 

def system_info_part1():
    Man = subprocess.run('whoami /groups', capture_output=True, text=True)
    out = Man.stdout
    
    if 'S-1-16-0' in out:
        out = 'Untrusted'
        
    elif 'S-1-16-4096' in out:
        out = 'Low '
        
    elif 'S-1-16-8192' in out:
        out = 'Medium'
    
    elif 'S-1-16-12288' in out:
        out  = 'High'
    else:
        out = 'System'
    
    inf = {'name' : socket.gethostname(),
           'login' : os.getlogin(),
           'versions' : platform.version(),
           'machinen' : platform.machine(),
           'OS BUILD' : platform.platform(),
           'OS' : platform.system(),
           'CPU' : platform.processor(),
           'timestamp' : datetime.now().isoformat(),
           'Prew' : os.system('whoami /priv'),
           'is_Admin' : ctypes.windll.shell32.IsUserAnAdmin(),
           'potato_attack': os.system("""powershell.exe -Command "whoami /priv | Select-String 'SeImpersonatePrivilege'\""""), #претвариться другим юзером
           'can_dump_lsass': os.system("""powershell.exe -Command "whoami /priv | Select-String 'SeDebugPrivilege'\""""), #способность дампить главный процесс lsass
           'UAC' : os.system('reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System" /v EnableLUA'), #возможность изменять файлы
           'Mandatory Label' : out} #степень доверия системы
    
    
    if inf['UAC'] == '0':
        inf['UAC'] = 'None'
    
    else:
        inf['UAC'] = 'Yes'
    
    
    if inf['can_dump_lsass'] == 0:
        inf['can_dump_lsass'] = 'None'
    
    else:
        inf['can_dump_lsass'] = 'Yes'
    
    if inf['potato_attack'] == 0:
        inf['potato_attack'] = 'None'
    else: 
        inf['potato_attack'] == 'Yes'
    
    if inf['is_Admin'] == 1:
        inf["is_Admin"] = 'Yes'
    else:
        inf['is_Admin'] = 'None'
     
    return inf

def system_info_part2(): #Patches 
    all_packages_str: str = ""
    
    try:
        reg_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\Packages"
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_READ)
        
        patches = []
        i = 0  
        while True:
            try:
                patch_name = winreg.EnumKey(key, i)
                patches.append(patch_name)  
                i += 1  
            except OSError:
                break
        winreg.CloseKey(key)
        
        all_packages_str = " | ".join(patches) #я тут поставил ' | ' чтоб безопасно было 
        
    except OSError:
        try:
            cmd = 'reg query "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Component Based Servicing\\Packages"'
            Pack_do = subprocess.run(cmd, text=True, capture_output=True, shell=True, encoding='utf-8')
            all_packages_str = Pack_do.stdout if Pack_do.stdout else ""
        except subprocess.SubprocessError:
            all_packages_str = "" 

    inf_part_2 = {
 
        'CVE-2020-0796' : 'NO' if 'KB4534310' in all_packages_str else 'YES', # JuicyPotato
        'CVE-2021-34527' : 'NO' if 'KB5000802' in all_packages_str else 'YES', # PrintSpoofer
        'CVE-2020-1472' : 'NO' if 'KB4577034' in all_packages_str else 'YES'   # Zerologon
    } 
    
    return inf_part_2
