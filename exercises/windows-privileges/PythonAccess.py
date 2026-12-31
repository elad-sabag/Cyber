import win32api
import win32con
import win32security



def get_process_privileges(pid, Privilege):
    '''
    lists the privileges of a specified process and optionally enables a requested privilege.
    :param pid:  the process id
    :param Privilege: the privilege the user want to add
    :return:
    '''
    pid = int(pid)
    try:
        process_handle = win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION, False, pid)
        token_handle = win32security.OpenProcessToken(process_handle,win32security.TOKEN_QUERY | win32security.TOKEN_ADJUST_PRIVILEGES,)
        privileges = win32security.GetTokenInformation(token_handle, win32security.TokenPrivileges)
    except Exception as e:
        print(str(e))
        return None
    target_luid = None
    for luid, attributes in privileges:
        priv_name = win32security.LookupPrivilegeName(None, luid)
        if attributes & win32security.SE_PRIVILEGE_ENABLED:
            state = "ENABLED"
        elif attributes & win32security.SE_PRIVILEGE_ENABLED_BY_DEFAULT:
            state = "ENABLED BY DEFAULT"
        else:
            state = "DISABLED"

        print(f"{priv_name} : {state}")
    if Privilege and priv_name.lower() == Privilege.strip().lower():
        target_luid = luid
    if Privilege:
        try:
            if not target_luid:
                target_luid = win32security.LookupPrivilegeValue(None, Privilege.strip())
            new_privileges = [(target_luid, win32security.SE_PRIVILEGE_ENABLED)]
            win32security.AdjustTokenPrivileges(token_handle, False, new_privileges)
            print(f"\n Successfully enabled privilege: {Privilege.strip()}")
        except Exception as e:
            print(f"\n Failed to enable privilege '{Privilege}': {e}")

if __name__ == '__main__':
    current_pid = input("Enter the pid you want to: ")
    Privilege = input("enter a privilege you want to add: ")
    get_process_privileges(current_pid, Privilege)
