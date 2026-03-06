import subprocess
import os
import sys

class LinuxUserManager:
    """A tool for managing Linux users and groups using Python."""

    def __init__(self):
        # Ensure the script is running with root/sudo privileges
        if os.getuid() != 0:
            print("[-] Error: This script must be run with sudo/root privileges.")
            sys.exit(1)

    def run_cmd(self, cmd):
        """Helper method to execute system commands and handle errors."""
        try:
            subprocess.run(cmd, check=True)
            print("[+] Operation successful.")
        except subprocess.CalledProcessError as e:
            print(f"[-] Command failed: {e}")
        except Exception as e:
            print(f"[-] An unexpected error occurred: {e}")

    # --- User Management Methods ---

    def add_user(self):
        """Creates a new user and sets their password securely."""
        username = input("Enter new username: ")
        password = input("Enter password: ")

        # Create user with a home directory (-m)
        self.run_cmd(["useradd", "-m", username])
        
        # Set password using Popen to avoid shell injection
        proc = subprocess.Popen(['chpasswd'], stdin=subprocess.PIPE, text=True)
        proc.communicate(input=f"{username}:{password}")

    def modify_user(self):
        """Updates specific attributes of an existing user."""
        username = input("Enter username to modify: ")
        print("\n1: Home Dir | 2: Primary Group | 3: Add to Group\n4: New Name | 5: Shell | 6: UID")
        choice = input("Select option: ")

        # Dictionary mapping for cleaner logic than multiple if-statements
        options = {
            "1": ["-d", "New path: "],
            "2": ["-g", "Group name: "],
            "3": ["-aG", "Group name: "],
            "4": ["-l", "New username: "],
            "5": ["-s", "Shell path: "],
            "6": ["-u", "New UID: "]
        }

        if choice in options:
            flag, prompt = options[choice]
            value = input(prompt)
            self.run_cmd(["usermod", flag, value, username])
        else:
            print("Invalid selection.")

    def list_users(self):
        """Parses /etc/passwd to show human users (UID >= 1000)."""
        print("\n" + "-"*30 + "\nSystem Users\n" + "-"*30)
        try:
            with open("/etc/passwd", "r") as f:
                for line in f:
                    parts = line.split(":")
                    # Typically, UIDs 1000+ are for human users
                    if int(parts[2]) >= 1000 and parts[0] != "nobody":
                        print(f"User: {parts[0]:<15} | UID: {parts[2]}")
        except FileNotFoundError:
            print("Error: Could not access /etc/passwd")

    def toggle_account(self, lock=True):
        """Locks (-L) or Unlocks (-U) a user account."""
        username = input("Enter username: ")
        flag = "-L" if lock else "-U"
        self.run_cmd(["usermod", flag, username])

    # --- Group Management Methods ---

    def list_groups(self):
        """Parses /etc/group to show created groups."""
        print("\n" + "-"*30 + "\nSystem Groups\n" + "-"*30)
        with open("/etc/group", "r") as f:
            for line in f:
                parts = line.split(":")
                if int(parts[2]) >= 1000:
                    print(f"Group: {parts[0]:<15} | GID: {parts[2]}")

# --- Main Interface Loop ---

def main():
    manager = LinuxUserManager()
    
    while True:
        print("\n--- Linux User Manager ---")
        print("1. Add User       5. Add Group")
        print("2. Modify User    6. List Groups")
        print("3. Delete User    7. Lock User")
        print("4. List Users     8. Unlock User")
        print("9. Change Pass    10. Exit")
        
        choice = input("\nChoice: ")

        if choice == "1": manager.add_user()
        elif choice == "2": manager.modify_user()
        elif choice == "3": 
            user = input("Username to delete: ")
            manager.run_cmd(["userdel", "-r", user])
        elif choice == "4": manager.list_users()
        elif choice == "5":
            grp = input("Group name: ")
            manager.run_cmd(["groupadd", grp])
        elif choice == "6": manager.list_groups()
        elif choice == "7": manager.toggle_account(lock=True)
        elif choice == "8": manager.toggle_account(lock=False)
        elif choice == "9":
            user = input("Username: ")
            pwd = input("New Password: ")
            proc = subprocess.Popen(['chpasswd'], stdin=subprocess.PIPE, text=True)
            proc.communicate(input=f"{user}:{pwd}")
        elif choice == "10":
            print("Exiting...")
            break

if __name__ == "__main__":
    main()