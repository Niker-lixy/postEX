import subprocess, socket, os, platform, os.path, json
import ctypes
import psutil, re
import winreg


def system_info_part6():
    info_part_6 = {
        'autorun_registry': [],
        'scheduled_tasks': [],
        'services': [],
        'writable_folders': [],
        'writable_services': []
    }

    try:
        autorun_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run")
        ]

        for hive, subkey in autorun_paths:
            try:
                key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ)
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        info_part_6['autorun_registry'].append({
                            'hive': 'HKLM' if hive == winreg.HKEY_LOCAL_MACHINE else 'HKCU',
                            'name': name,
                            'path': value
                        })
                        i += 1
                    except OSError:
                        break
                winreg.CloseKey(key)
            except (FileNotFoundError, OSError):
                pass
    except Exception:
        pass

    try:
        schtasks_output = subprocess.run(
            'schtasks /query /fo LIST /v',
            capture_output=True, text=True, encoding='cp866', shell=True, timeout=30
        ).stdout

        blocks = schtasks_output.split('\n\n')
        for block in blocks:
            task_info = {}
            for line in block.splitlines():
                if 'TaskName:' in line:
                    task_info['name'] = line.split(':', 1)[1].strip()
                elif 'Task To Run:' in line:
                    task_info['task_to_run'] = line.split(':', 1)[1].strip()
                elif 'Run As User:' in line:
                    task_info['run_as'] = line.split(':', 1)[1].strip()
                elif 'Schedule Type:' in line:
                    task_info['schedule'] = line.split(':', 1)[1].strip()
                elif 'Status:' in line:
                    task_info['status'] = line.split(':', 1)[1].strip()

            if task_info.get('name'):
                info_part_6['scheduled_tasks'].append(task_info)
    except subprocess.TimeoutExpired:
        pass
    except Exception:
        pass

    try:
        sc_output = subprocess.run(
            'sc query state= all',
            capture_output=True, text=True, encoding='cp866', shell=True, timeout=10
        ).stdout

        services = []
        current_service = {}

        for line in sc_output.splitlines():
            line = line.strip()
            if line.startswith('SERVICE_NAME:'):
                if current_service:
                    services.append(current_service)
                current_service = {'name': line.split(':', 1)[1].strip()}
            elif line.startswith('DISPLAY_NAME:'):
                if current_service:
                    current_service['display'] = line.split(':', 1)[1].strip()
            elif line.startswith('STATE'):
                if current_service:
                    parts = line.split()
                    state = ''
                    for i, p in enumerate(parts):
                        if p.isdigit() and len(p) == 4:
                            break
                        state += p + ' '
                    current_service['state'] = state.strip()

        if current_service:
            services.append(current_service)

        for svc in services:
            svc_name = svc.get('name', '')
            if not svc_name:
                continue

            try:
                sc_qc = subprocess.run(
                    f'sc qc "{svc_name}"',
                    capture_output=True, text=True, encoding='cp866', shell=True, timeout=5
                ).stdout

                for line in sc_qc.splitlines():
                    if 'BINARY_PATH_NAME' in line:
                        svc['binary_path'] = line.split(':', 1)[1].strip()
                    elif 'START_TYPE' in line:
                        svc['start_type'] = line.split(':', 1)[1].strip()
            except subprocess.TimeoutExpired:
                svc['binary_path'] = 'timeout'
            except Exception:
                pass

        info_part_6['services'] = services
    except subprocess.TimeoutExpired:
        pass
    except Exception:
        pass

    test_folders = [
        os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Temp'),
        'C:\\Users\\Public',
        'C:\\ProgramData'
    ]

    for folder in test_folders:
        try:
            test_file = os.path.join(folder, 'recon_test.tmp')
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            info_part_6['writable_folders'].append({
                'path': folder,
                'writable': True
            })
        except Exception:
            info_part_6['writable_folders'].append({
                'path': folder,
                'writable': False
            })

    for svc in info_part_6.get('services', []):
        binary_path = svc.get('binary_path', '')
        if binary_path and binary_path != 'timeout':
            path_clean = binary_path.strip('"')
            if os.path.exists(path_clean):
                try:
                    os.access(path_clean, os.W_OK)
                    svc['binary_writable'] = True
                except Exception:
                    svc['binary_writable'] = False
            else:
                svc['binary_writable'] = None
        else:
            svc['binary_writable'] = None

    writable_svcs = [s for s in info_part_6.get('services', []) if s.get('binary_writable')]
    info_part_6['writable_services'] = writable_svcs

    return info_part_6