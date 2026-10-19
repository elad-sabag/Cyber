import win32api
import win32con
import win32security
import os


def get_process_privileges(pid, Privilege):
    try:
        process_handle = win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION, False, pid)
        token_handle = win32security.OpenProcessToken(process_handle, win32security.TOKEN_QUERY)
        privileges = win32security.GetTokenInformation(token_handle, win32security.TokenPrivileges)
    except Exception as e:
        print(str(e))
        return None

    for luid, attributes in privileges:
        priv_name = win32security.LookupPrivilegeName(None, luid)
        if attributes & win32security.SE_PRIVILEGE_ENABLED:
            state = "ENABLED"
        elif attributes & win32security.SE_PRIVILEGE_ENABLED_BY_DEFAULT:
            state = "ENABLED BY DEFAULT"
        else:
            state = "DISABLED"

        print(f"{priv_name} : {state}")

if __name__ == '__main__':
    current_pid = input("Enter the pid you want to: ")
    Privilege = input("enter a privilege you want to add: ")
    get_process_privileges(current_pid, Privilege)
