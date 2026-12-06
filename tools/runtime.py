import psutil
import ctypes
from ctypes import wintypes
import time
import threading
import hashlib

kernel32 = ctypes.WinDLL("kernel32.dll", use_last_error=True)

PROCESS_VM_READ = 0x10
PROCESS_QUERY_INFORMATION = 0x400
TH32CS_SNAPMODULE =  0x8
TH32CS_SNAPMODULE32 = 0x10
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
TRIALMODE_VTABLE_RVA = 0x5610D8
TRIALMENU_VTABLE_RVA = 0x560F34
MEM_COMMIT = 0x1000
MEM_PRIVATE = 0x20000
PAGE_READWRITE = 0x04
CHUNK_SIZE = 1024 * 1024
PROCESS_VM_WRITE = 0x0020
PROCESS_VM_OPERATION = 0x0008
EXPECTED_EXE_SHA256 = "5D724595A8AB3C6C6D6F4959187F756F5BE35BB497E51E5233C4E73B18B0B9EB"

class MODULEENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("th32ModuleID", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("GlblcntUsage", wintypes.DWORD),
        ("ProccntUsage", wintypes.DWORD),
        ("modBaseAddr", ctypes.POINTER(wintypes.BYTE)),
        ("modBaseSize", wintypes.DWORD),
        ("hModule", wintypes.HMODULE),
        ("szModule", wintypes.WCHAR * 256),
        ("szExePath", wintypes.WCHAR * 260)



    ]
class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_void_p),
        ("AllocationBase", ctypes.c_void_p),
        ("AllocationProtect", wintypes.DWORD),
        ("PartitionId", wintypes.WORD),
        ("RegionSize", ctypes.c_size_t),
        ("State", wintypes.DWORD),
        ("Protect", wintypes.DWORD),
        ("Type", wintypes.DWORD)        
    ]

OPPONENT_CONFIG = {
    37: {
        4: 13,
        5: 17,
        6: 10
    }
}

kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.CloseHandle.argtypes = [wintypes.HANDLE] 
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.ReadProcessMemory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
kernel32.ReadProcessMemory.restype = wintypes.BOOL
kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
kernel32.Module32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MODULEENTRY32W)]
kernel32.Module32FirstW.restype = wintypes.BOOL
kernel32.Module32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MODULEENTRY32W)]
kernel32.Module32NextW.restype = wintypes.BOOL
kernel32.VirtualQueryEx.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.POINTER(MEMORY_BASIC_INFORMATION), ctypes.c_size_t]
kernel32.VirtualQueryEx.restype = ctypes.c_size_t
kernel32.WriteProcessMemory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
kernel32.WriteProcessMemory.restype = wintypes.BOOL





def find_game_process():

    for process in psutil.process_iter():

        try:
            if process.name() == "SSFIV.exe":
                return process.pid
            
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

def open_game_process(pid):
    handle = kernel32.OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_INFORMATION | PROCESS_VM_OPERATION | PROCESS_VM_WRITE, False, pid)

    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    
    return handle


def read_memory(handle, address, size):
    buffer = ctypes.create_string_buffer(size)
    bytes_read = ctypes.c_size_t(0)
    ptr = ctypes.byref(bytes_read)
    success = kernel32.ReadProcessMemory(handle, address, buffer, size, ptr)
    if not success:
        raise ctypes.WinError(ctypes.get_last_error())

    return buffer.raw[:bytes_read.value]

def get_module_base(pid):
    snapshot = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPMODULE32 | TH32CS_SNAPMODULE , pid)
    if snapshot == INVALID_HANDLE_VALUE:
        raise ctypes.WinError(ctypes.get_last_error())
    
    try:

        entry = MODULEENTRY32W()
        entry.dwSize = ctypes.sizeof(entry)
        success = kernel32.Module32FirstW(snapshot, ctypes.byref(entry))

        while success:
            if entry.szModule == "SSFIV.exe":
                addr = ctypes.cast(entry.modBaseAddr, ctypes.c_void_p).value
                
                return addr
            else:
                success = kernel32.Module32NextW(snapshot, ctypes.byref(entry))
        return None

    finally:
        kernel32.CloseHandle(snapshot)

def enumerate_memory_regions(handle):
    address = 0
    mbi = MEMORY_BASIC_INFORMATION()

    while address < 0x100000000:

        result = kernel32.VirtualQueryEx(handle, address, ctypes.byref(mbi), ctypes.sizeof(mbi))
        if result == 0:
            break

        if (mbi.State == MEM_COMMIT and mbi.Type == MEM_PRIVATE and mbi.Protect == PAGE_READWRITE):
        
            yield mbi.BaseAddress or 0, mbi.RegionSize
        next_address = (mbi.BaseAddress or 0) + mbi.RegionSize

        if next_address <= address:
            break
        address = next_address


def find_trial_mode(handle, module_base, stop_event):
    vtable_address = TRIALMODE_VTABLE_RVA + module_base
    signature = vtable_address.to_bytes(4, byteorder="little")
    overlap = len(signature) - 1
    print(signature.hex(" "))
    for base, size in enumerate_memory_regions(handle):
        for chunk_offset in range(0, size, CHUNK_SIZE - overlap):
            if stop_event.is_set():
                return None
            chunk_address = base + chunk_offset
            chunk_size = min(CHUNK_SIZE, size - chunk_offset)
            try:
                data = read_memory(handle, chunk_address, chunk_size)
            except OSError:
                continue

            offset = data.find(signature)
            while offset >= 0:
                if stop_event.is_set():
                    return None
                try:

                    match_address = chunk_address + offset
                    name = read_memory(handle, match_address + 0x0C, 9)
                    if is_trial_mode_valid(handle, match_address, module_base):
                        print("TRIALMODE: " + hex(match_address), name)

                        return match_address
                        
                except OSError:
                    pass
                offset = data.find(signature, offset + 1)
    return None

def read_trial_state(handle, address):
    
    p1 = read_memory(handle, address + 0x58, 1)
    p1id = int.from_bytes(p1, byteorder="little")
    p2 = read_memory(handle, address + 0x68, 1)
    p2id = int.from_bytes(p2, byteorder="little")
    trialno = read_memory(handle, address + 0x7C, 4)
    trialid = int.from_bytes(trialno, byteorder="little")  
    p2flag = read_memory(handle, address + 0x74, 4)
    p2flag_value = int.from_bytes(p2flag, byteorder="little")    
    return p1id, p2id, trialid, p2flag_value

def monitor_trial_state(handle, address, module_base, opponent_config, stop_event):
    previous_state = None
    previous_event_valid = None

    while not stop_event.is_set():
        try:
            if not is_trial_mode_valid(handle, address, module_base):
                print("TrialMode object no longer valid.")
                return

            current_state = read_trial_state(handle, address)
            event_controller = get_event_controller(handle, address)
            event_index =  get_event_index(handle, event_controller)
            event_object = get_event_object(handle, event_controller, event_index)
            event_valid = is_trial_menu_valid(handle, event_object, module_base)
            if event_valid != previous_event_valid:
                print("Event Index:", event_index)
                print("TrialMenu Valid:", event_valid)
                if previous_event_valid is True and event_valid is False:
                    print("Trial Menu exited")
                    # controller_data = read_memory(handle, event_controller, 0x238)
                    # for data in range(0, len(controller_data), 16):
                       # chunk = controller_data[data:data + 16]
                       # print(f"0x{data:03X}: {chunk.hex(' ')}")
                    if 0 <= event_index <= 15:
                        next_index = (event_index + 1) % 16

                        next_event_slot = event_controller + 0x28 + next_index * 0x18
                        next_ev_slot = read_memory(handle, next_event_slot + 0x10, 4)
                        next_int = int.from_bytes(next_ev_slot, byteorder="little")
                        print("Next Event State:", next_int)
                        next_event_object = get_event_object(handle, event_controller, next_index)
                        if next_event_object is not None:
                            next_event_name = read_memory(handle, next_event_object + 0x0C, 16)
                            print("Next Event Name: ", next_event_name)
                            if next_int == 3 and next_event_name.startswith(b"Versus\x00"):
                                character_config = opponent_config.get(current_state[0], {})
                                if current_state[1] == 26 and current_state[0] == 37:
                                    opponent_id = character_config.get(current_state[2])
                                    if opponent_id is not None:

                                        opponent = opponent_id.to_bytes(1, byteorder="little")
                                        if not is_trial_mode_valid(handle, address, module_base):
                                            return

                                        if stop_event.is_set():
                                            return
                                        write_memory(handle, address + 0x68, opponent)
                                        print("Opponent memory write successful")

                    
                previous_event_valid = event_valid
            if current_state != previous_state:
                
            
            
                    

                print("P1: ", current_state[0])
                print("P2: ", current_state[1])
                print("Trial: ", current_state[2] + 1)
                print("TrialFlag: ", current_state[3])
                previous_state = current_state
            time.sleep(0.001)
        except OSError:
            print("TrialMode memory no longer accessible.")
            return

def is_trial_mode_valid(handle, address, module_base):
    
    try:
        vtable_address = TRIALMODE_VTABLE_RVA + module_base
        signature = vtable_address.to_bytes(4, byteorder="little")
        actual_signature = read_memory(handle, address, 4)
        name = read_memory(handle, address + 0x0C, 9)
        if actual_signature == signature and name == b"TrialMode":
            return True
        return False
    except OSError:
        return False

def dump_trial_mode(handle, address):
    tmodeobject = read_memory(handle, address, 128)
    print(tmodeobject.hex(" "))

def inspect_trial_resources(handle, address):
    tmodeobject = read_memory(handle, address + 0x54, 4)
    resource_address = int.from_bytes(tmodeobject, byteorder="little")      
    print(hex(resource_address))
    data = read_memory(handle, resource_address, 128)
    print(data.hex(" "))

def write_memory(handle, address, data):
    buffer = ctypes.create_string_buffer(data)
    bytes_written = ctypes.c_size_t()
    success = kernel32.WriteProcessMemory(handle, address, buffer, len(data), ctypes.byref(bytes_written))
    if not success:
        raise ctypes.WinError(ctypes.get_last_error())
    if bytes_written.value != len(data):
        raise OSError

def get_event_controller(handle, address):
    
    controller = read_memory(handle, address + 0x44, 4)
    controller_int = int.from_bytes(controller, byteorder="little")
    return controller_int   

def get_event_index(handle, controller):
    index = read_memory(handle, controller + 0x1AC, 4)
    index_int = int.from_bytes(index, byteorder="little", signed=True)
    return index_int  

def get_event_object(handle, controller, index):
    if index < 0 or index > 15:
        return None
    event_slot = controller + 0x28 + index * 0x18
    event = read_memory(handle, event_slot, 4)
    event_int = int.from_bytes(event, byteorder="little")
    if event_int == 0:
        return None
    return event_int

def is_trial_menu_valid(handle, address, module_base):
    if address is None:
        return False

    try:
        vtable_address = TRIALMENU_VTABLE_RVA + module_base
        signature = vtable_address.to_bytes(4, byteorder="little")
        actual_signature = read_memory(handle, address, 4)
        name = read_memory(handle, address + 0x0C, 9)
        if actual_signature == signature and name == b"TrialMenu":
            return True
        return False
    except OSError:
        return False


def start_runtime(opponent_config, stop_event):
    pid = find_game_process()

    

    if pid is not None:
        if verify_game_executable(pid) is False:
            print("Unsupported game executable")
            return
        module = get_module_base(pid)
        
        if module is not None:
            handle = open_game_process(pid)

            

            try:            
                address = find_trial_mode(handle, module, stop_event)
                if stop_event.is_set():
                    print("Runtime cancelled")
                    return
                
                if address is not None:
                    monitor_trial_state(handle, address, module, opponent_config, stop_event)
                else:
                    print("Trial mode not found.")


                

            finally:
                print("Closing process handle")
                kernel32.CloseHandle(handle)
                print("Process handle closed")

def verify_game_executable(pid):

    try:
        process = psutil.Process(pid)
        exe_path = process.exe()
        with open(exe_path, "rb") as f:
            exe_hash = hashlib.file_digest(f, "sha256").hexdigest().upper()
            if exe_hash == EXPECTED_EXE_SHA256:
                return True
            else:
                return False
    except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
        return False



if __name__ == "__main__":
    stop_event = threading.Event()
    runtime_thread = threading.Thread(target=start_runtime, args=(OPPONENT_CONFIG, stop_event))
    runtime_thread.start()
    input("Press Enter to stop the runtime...")
    stop_event.set()
    runtime_thread.join()


        


    
    
